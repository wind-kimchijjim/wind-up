package com.project.back.chat.service;

import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;

public interface ChatService {
    ClientWineRecommendationResponse getRecommendChat(String sessionId, WineRecommendationRequest request);
    String getNewSessionId();
    ClientWineRecommendationResponse getWineFoodRecommendChat(String sessionId, Long wineId);
}
