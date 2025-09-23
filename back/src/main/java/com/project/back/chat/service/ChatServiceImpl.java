package com.project.back.chat.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineFoodPairingRequest;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.dto.response.WineRecommendationResponse;
import com.project.back.chat.repository.ConversationRepository;
import com.project.back.common.domain.Conversation;
import com.project.back.common.domain.Wine;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import com.project.back.wine.repository.WineRepository;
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
    private final WineRepository wineRepository;
    private final ConversationRepository conversationRepository;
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
        String endpoint = "/chat/recommend";
        return callWineRecommendationApi(endpoint, wineRecommendationRequest, sessionId);
    }

    @Override
    public String getNewSessionId() {
        return UUID.randomUUID().toString();
    }

    @Override
    public String getNewSessionIdForUser(UUID userUuid) {
        UUID newSessionId = UUID.randomUUID();
        conversationRepository.save(Conversation.builder()
                        .userUuid(userUuid)
                        .title("제목 없음")
                        .sessionId(newSessionId)
                .build());
        return newSessionId.toString();
    }

    @Override
    public ClientWineRecommendationResponse getWineFoodRecommendChat(String sessionId, Long wineId) {
        Wine wine = wineRepository.findById(wineId)
                .orElseThrow(() -> {
                    return new BaseException(BaseResponseStatus.NO_EXIST_WINE);
                });
        WineFoodPairingRequest wineFoodPairingRequest = WineFoodPairingRequest.builder()
                .id(wine.getId())
                .name(wine.getName())
                .type(wine.getType())
                .region(wine.getRegion())
                .grapeVariety(wine.getGrapes())
                .vintage(wine.getVintage())
                .description(wine.getDescription())
                .abv(wine.getAbv())
                .sweet(wine.getSweet())
                .fizzy(wine.getFizzy())
                .bold(wine.getBold())
                .tannic(wine.getTannic())
                .acidic(wine.getAcidic())
                .pairings(wine.getPairings())
                .notes(wine.getNotes())
                .build();

        String endpoint = "/chat/recommend/food-paring";
        return callWineRecommendationApi(endpoint, wineFoodPairingRequest, sessionId);
    }

    private <T> ClientWineRecommendationResponse callWineRecommendationApi (String endpoint, T body, String sessionId) {
        String jsonResponse = webClient.post()
                .uri(pythonServiceUrl + endpoint)
                .bodyValue(body)
                .retrieve()
                .bodyToMono(String.class)
                .block();

        WineRecommendationResponse pythonResponse;

        try {
            pythonResponse = objectMapper.readValue(jsonResponse, WineRecommendationResponse.class);
            chatRedisService.saveAiResponse(sessionId, pythonResponse.getAiResponse(), pythonResponse.getWineRecommendations());
        } catch (JsonProcessingException e) {
            log.error("Failed to parse AI server response: {}", jsonResponse, e);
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
}

