package com.project.back.chat.controller;

import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.service.ChatService;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.CommonResponseEntity;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/chat")
@RequiredArgsConstructor
@Tag(name = "Chatting API")
public class ChatApiController {

    private final ChatService chatService;

    @PostMapping("/sessions/{sessionId}/messages")
    @Operation(summary = "채팅 메시지 전달 및 답변 수신 API")
    public BaseResponse<ClientWineRecommendationResponse> getRecommendChat(
            @RequestBody WineRecommendationRequest request,
            @PathVariable Integer sessionId
    ) {
        ClientWineRecommendationResponse response = chatService.getRecommendChat(request);
        return new BaseResponse<>(response);
    }


    @PostMapping("/sessions")
    @Operation(summary = "새로운 채팅 세션 생성 API")
    public BaseResponse<?> startNewRecommendChat() {

        return new BaseResponse<>();
    }

}
