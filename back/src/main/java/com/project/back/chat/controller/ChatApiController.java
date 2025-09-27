package com.project.back.chat.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineRecommendationLikeRequest;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ChatSessionListResponseDto;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.service.ChatRedisService;
import com.project.back.chat.service.ChatService;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.exception.BaseException;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/chat")
@RequiredArgsConstructor
@Tag(name = "Chatting API")
public class ChatApiController {

    private final ChatService chatService;
    private final ChatRedisService chatRedisService;

    @PostMapping("/sessions/{sessionId}/messages")
    @Operation(summary = "채팅 메시지 전달 및 답변 수신 API")
    public BaseResponse<ClientWineRecommendationResponse> getRecommendChat(
            @Valid @RequestBody WineRecommendationRequest message,
            @PathVariable String sessionId
    ) {
        ClientWineRecommendationResponse response = chatService.getRecommendChat(sessionId, message);
        return new BaseResponse<>(response);
    }


    @PostMapping("/sessions")
    @Operation(summary = "새로운 채팅 세션 생성 API")
    public BaseResponse<?> startNewRecommendChat(
            @AuthenticationPrincipal CustomPrincipal user
    ) {
        String sessionId;
        if (user == null) {
            sessionId = chatService.getNewSessionId();
        } else {
            UUID userId = user.getUserUuid();
            sessionId = chatService.getNewSessionId(userId);
        }
        return new BaseResponse<>(Map.of("sessionId", sessionId));
    }

    @GetMapping("/sessions")
    @Operation(summary = "채팅 대화 세션 목록 조회 ")
    public BaseResponse<?> findWineRecommendChatSessionList(
            @AuthenticationPrincipal CustomPrincipal user
    ) {
        UUID userId = user.getUserUuid();
        List<ChatSessionListResponseDto> response = chatService.getChatSessionList(userId);
        return new BaseResponse<>(response);
    }

    @GetMapping("/sessions/{sessionId}/messages")
    @Operation(summary = "채팅 대화 히스토리 조회")
    public BaseResponse<?> findWineRecommendChatHistory(
            @PathVariable String sessionId,
            @RequestParam(required = false, defaultValue = "10") Integer limit,
            @RequestParam(required = false, defaultValue = "0") Integer cursor
    ) {
        List<ChatMessageDto> response = chatRedisService.getRecentChatHistoryWithCursor(sessionId, cursor, limit);
//        List<ChatMessageDto> response = chatService.getRecentChatHistoryWithCursor(sessionId, cursor, limit);
        return new BaseResponse<>(response);
    }

    @GetMapping("/sessions/{sessionId}/wines/{wineId}/food-pairing")
    @Operation(summary = "와인-음식 페어링 추천")
    public BaseResponse<?> getWineFoodRecommendChat(
            @PathVariable String sessionId,
            @PathVariable Long wineId) {
        ClientWineRecommendationResponse response = chatService.getWineFoodRecommendChat(sessionId, wineId);
        return new BaseResponse<>(response);
    }

    @PostMapping("/messages/like")
    @Operation(summary = "와인 추천 좋아요/싫어요 기능 추가")
    public BaseResponse<?> insertWineRecommendLikeOrDislike(
            @RequestBody WineRecommendationLikeRequest wineRecommendationLikeRequest
    ) {
        chatService.updateWineRecommendIsLike(wineRecommendationLikeRequest);
        return new BaseResponse<>();
    }
    @DeleteMapping("/sessions/{sessionId}")
    @Operation(summary ="채팅 세션 삭제")
    public BaseResponse<?> deleteWineRecommendChatSession(
            @PathVariable String sessionId,
            @AuthenticationPrincipal CustomPrincipal user
    ) {
        UUID userUuid = user.getUserUuid();
        chatService.deleteChatSession(userUuid, sessionId);
        return new BaseResponse<>();
    }
}


