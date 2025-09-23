package com.project.back.chat.controller;

import com.project.back.auth.jwt.JwtTokenProvider;
import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.service.ChatRedisService;
import com.project.back.chat.service.ChatService;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/chat")
@RequiredArgsConstructor
@Tag(name = "Chatting API")
public class ChatApiController {
    private final JwtTokenProvider jwtTokenProvider;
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
    public BaseResponse<?> startNewRecommendChat(HttpServletRequest request) {
        String token = jwtTokenProvider.extractTokenFromRequest(request);

        if (token != null) {
            UUID userUuid = jwtTokenProvider.getUserIdFromRequest(token);
            if (userUuid != null) {
                // 유효한 토큰을 가진 회원
                String sessionId = chatService.getUserIdFromRequest(userUuid);
                return new BaseResponse<>(Map.of("sessionId", sessionId));
            } else {
                // 토큰은 있지만 유효하지 않음
                throw new BaseException(BaseResponseStatus.WRONG_JWT_TOKEN);
            }
        } else {
            // 토큰 없음 - 비회원
            String sessionId = chatService.getNewSessionId();
            return new BaseResponse<>(Map.of("sessionId", sessionId));
        }
    }

    @GetMapping("/sessions/{sessionId}/messages")
    @Operation(summary = "채팅 대화 히스토리 조회")
    public BaseResponse<?> findWineRecommendChatHistory(
            @PathVariable String sessionId,
            @RequestParam(required = false, defaultValue = "10") Integer limit,
            @RequestParam(required = false, defaultValue = "0") Integer cursor
    ) {
        List<ChatMessageDto> response = chatRedisService.getRecentChatHistoryWithCursor(sessionId, cursor, limit);
        return new BaseResponse<>(response);
    }

    @GetMapping("/sessions/{sessionId}/wines/{wineId}/food-pairing")
    @Operation(summary = "와인-음식 페어링 추천")
    public BaseResponse<?> getWineFoodRecommendChat(
            @PathVariable String sessionId,
            @PathVariable Long wineId ) {
        ClientWineRecommendationResponse response = chatService.getWineFoodRecommendChat(sessionId, wineId);
        return new BaseResponse<>(response);
    }
}
