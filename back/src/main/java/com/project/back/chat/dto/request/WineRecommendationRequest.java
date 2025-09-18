package com.project.back.chat.dto.request;

import lombok.*;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class WineRecommendationRequest {
    String message;
    String[] context;
}
