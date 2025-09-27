package com.project.back.chat.service;

import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.response.WineRecommendationDto;

import java.util.List;

public interface ChatRedisService {
    public void saveUserMessage(String sessionId, String message, Long messageId);
    public void saveAiResponse(String sessionId, String message, List<WineRecommendationDto> recommendWine, Long messageId);
    public List<ChatMessageDto> getRecentChatHistory(String sessionId, int limit);
    public List<ChatMessageDto> getRecentChatHistoryWithCursor(String sessionId, int cursor, int limit);
    public List<ChatMessageDto> getAllChatHistory(String sessionId);
    public void deleteChatHistory(String sessionId);
}
