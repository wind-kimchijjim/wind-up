package com.project.back.chat.service;

import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;

import java.util.UUID;

public interface ChatService {
    ClientWineRecommendationResponse getRecommendChat(String sessionId, WineRecommendationRequest request);
    String getNewSessionId();
    String getNewSessionIdForUser(UUID userUuid);
    ClientWineRecommendationResponse getWineFoodRecommendChat(String sessionId, Long wineId);
}
