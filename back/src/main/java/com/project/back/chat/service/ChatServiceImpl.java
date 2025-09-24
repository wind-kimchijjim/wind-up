package com.project.back.chat.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.dto.response.WineRecommendationResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Slf4j
public class ChatServiceImpl implements ChatService{

    private final WebClient webClient;
    private final ChatRedisService chatRedisService;
    private final ObjectMapper objectMapper = new ObjectMapper()
            .setPropertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE);

    @Value("${python.service.url}")
    private String pythonServiceUrl;

    @Override
    public ClientWineRecommendationResponse getRecommendChat(String sessionId, WineRecommendationRequest request) {
        chatRedisService.saveUserMessage(sessionId, request.getMessage());

        // context에 대화 기록 추가
        List<ChatMessageDto> context = chatRedisService.getRecentChatHistory(sessionId, 8);
        WineRecommendationRequest wineRecommendationRequest = new WineRecommendationRequest(request.getMessage(), context);

        String jsonResponse = webClient.post()
                .uri(pythonServiceUrl + "/chat/recommend")
                .bodyValue(wineRecommendationRequest)
                .retrieve()
                .bodyToMono(String.class)
                .block();

        log.info("Python Server Response: {}", jsonResponse);
        WineRecommendationResponse pythonResponse;
        try {
            pythonResponse = objectMapper.readValue(jsonResponse, WineRecommendationResponse.class);
            chatRedisService.saveAiResponse(sessionId, pythonResponse.getAiResponse(), pythonResponse.getWineRecommendations());
        } catch (JsonProcessingException e) {
            log.error("Failed to parse python response", e);
            throw new RuntimeException(e);
        }

        if (pythonResponse == null) {
            log.error("python response가 비어있음");
            throw new BaseException(BaseResponseStatus.INTERNAL_SERVER_ERROR);
        }
        return ClientWineRecommendationResponse.builder()
                .aiResponse(pythonResponse.getAiResponse())
                .needsWineRecommendation(pythonResponse.getNeedsWineRecommendation())
                .wineRecommendations(pythonResponse.getWineRecommendations())
                .recommendationCount(pythonResponse.getRecommendationCount())
                .build();
    }

    @Override
    public String getNewSessionId() {
        return UUID.randomUUID().toString();
    }
}

