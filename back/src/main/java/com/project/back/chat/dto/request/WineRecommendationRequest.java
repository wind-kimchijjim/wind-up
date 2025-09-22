package com.project.back.chat.dto.request;

import lombok.*;

import java.util.List;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class WineRecommendationRequest {
    String message;
    List<ChatMessageDto> context;
}
