package com.project.back.chat.service;

import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.response.WineRecommendationDto;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class ChatRedisServiceImpl implements ChatRedisService{

    private final RedisTemplate<String, Object> redisTemplate;
    private static final String CHAT_KEY_PREFIX = "chat-wine-recommend:";
    private static final int MAX_CHAT_HISTORY = 100;  // 메시지는 최대 100개만 유지

    private final String USER = "USER";
    private final String AI = "ASSISTANT";


    @Override
    public void saveUserMessage(String sessionId, String message, Long messageId) {
        ChatMessageDto userMsg = new ChatMessageDto(USER, message, messageId);
        saveChatMessage(sessionId, userMsg);

    }

    @Override
    public void saveAiResponse(String sessionId, String message, List<WineRecommendationDto> recommendWine, Long messageId) {
        ChatMessageDto aiMsg = new ChatMessageDto(AI, message, recommendWine, messageId);
        saveChatMessage(sessionId, aiMsg);
    }

    // 채팅 내역 최근 limit개 만큼 조회
    @Override
    public List<ChatMessageDto> getRecentChatHistory(String sessionId, int limit) {
        String chatKey = CHAT_KEY_PREFIX + sessionId;
        List<Object> rawMessages = redisTemplate.opsForList().range(chatKey, -limit, -1);

        return rawMessages.stream()
                .map(obj -> (ChatMessageDto) obj)
                .collect(Collectors.toList());
    }

    @Override
    public List<ChatMessageDto> getRecentChatHistoryWithCursor(String sessionId, int cursor, int limit) {
        String chatKey = CHAT_KEY_PREFIX + sessionId;

        Long totalSize = redisTemplate.opsForList().size(chatKey);

        if (totalSize == null || totalSize <= cursor) {
            System.out.println("Early return - no data");
            return new ArrayList<>();
        }

        long start = totalSize - cursor - limit;
        long end = totalSize - cursor - 1;

        if (start < 0) start = 0;
        if (end < start) return new ArrayList<>();

        List<Object> rawMessages = redisTemplate.opsForList().range(chatKey, start, end);
        System.out.println("result size: " + rawMessages.size());

        return rawMessages.stream()
                .map(obj -> (ChatMessageDto) obj)
                .collect(Collectors.toList());
    }

    // 전체 채팅 내역 조회
    public List<ChatMessageDto> getAllChatHistory(String sessionId) {
        String chatKey = CHAT_KEY_PREFIX + sessionId;
        List<Object> rawMessages = redisTemplate.opsForList().range(chatKey, 0, -1);

        return rawMessages.stream()
                .map(obj -> (ChatMessageDto) obj)
                .collect(Collectors.toList());
    }

    private void saveChatMessage(String sessionId, ChatMessageDto message) {
        String chatKey = CHAT_KEY_PREFIX + sessionId;
        redisTemplate.opsForList().rightPush(chatKey, message);
        redisTemplate.opsForList().trim(chatKey, -MAX_CHAT_HISTORY, -1);
        redisTemplate.expire(chatKey, Duration.ofHours(24));
    }

    public void deleteChatHistory(String sessionId) {
        String chatKey = CHAT_KEY_PREFIX + sessionId;
        Boolean deleted = redisTemplate.delete(chatKey);
        if (deleted == null || !deleted) {
            log.error("redis session key 삭제 실패 , sessionId: {}", sessionId);
        }
    }
}
