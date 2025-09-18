package com.project.back.chat.controller;

import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.service.ChatService;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.CommonResponseEntity;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/chat")
@RequiredArgsConstructor
public class ChatApiController {

    private final ChatService chatService;

    @PostMapping("/sessions/{sessionId}/messages")
    public BaseResponse<ClientWineRecommendationResponse> getRecommendChat(
            @RequestBody WineRecommendationRequest request,
            @PathVariable Integer sessionId
    ) {
        ClientWineRecommendationResponse response = chatService.getRecommendChat(request);
        return new BaseResponse<>(response);
    }

}
