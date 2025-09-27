package com.project.back.chat.service;

import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineRecommendationLikeRequest;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ChatSessionListResponseDto;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;

import java.util.List;
import java.util.UUID;

public interface ChatService {
    ClientWineRecommendationResponse getRecommendChat(String sessionId, WineRecommendationRequest request);
    List<ChatSessionListResponseDto> getChatSessionList(UUID userId);
    String getNewSessionId();
    String getNewSessionId(UUID userId);
    ClientWineRecommendationResponse getWineFoodRecommendChat(String sessionId, Long wineId);
    void updateWineRecommendIsLike(WineRecommendationLikeRequest wineLike);
    List<ChatMessageDto> getRecentChatHistoryWithCursor(String sessionId, int cursor, int limit);
    void deleteChatSession(UUID userId, String sessionId);
}
