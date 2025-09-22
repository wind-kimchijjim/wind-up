package com.project.back.chat.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.dto.response.WineRecommendationResponse;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

@Service
@RequiredArgsConstructor
public class ChatServiceImpl implements ChatService{

    private final WebClient webClient;
    private static final Logger logger = LoggerFactory.getLogger(ChatServiceImpl.class);

    @Value("${python.service.url}")
    private String pythonServiceUrl;

    @Override
    public ClientWineRecommendationResponse getRecommendChat(WineRecommendationRequest wineRecommendationRequest) {
        String jsonResponse = webClient.post()
                .uri(pythonServiceUrl + "/chat/recommend")
                .bodyValue(wineRecommendationRequest)
                .retrieve()
                .bodyToMono(String.class)
                .block();

        logger.info("Python Server Response: {}", jsonResponse);

        ObjectMapper objectMapper = new ObjectMapper()
                .setPropertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE);

        WineRecommendationResponse pythonResponse;
        try {
            pythonResponse = objectMapper.readValue(jsonResponse, WineRecommendationResponse.class);
        } catch (JsonProcessingException e) {
            logger.error("Failed to parse python response", e);
            throw new RuntimeException(e);
        }

        if (pythonResponse == null) {
            return null; // 또는 예외 처리
        }

        return ClientWineRecommendationResponse.builder()
                .aiResponse(pythonResponse.getAiResponse())
                .needsWineRecommendation(pythonResponse.getNeedsWineRecommendation())
                .wineRecommendations(pythonResponse.getWineRecommendations())
                .recommendationCount(pythonResponse.getRecommendationCount())
                .build();
    }
}

