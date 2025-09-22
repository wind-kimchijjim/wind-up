package com.project.back.chat.dto.request;

import com.project.back.chat.dto.response.WineRecommendationDto;
import lombok.*;

import java.util.List;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class ChatMessageDto {
    private String role;
    private String message;
    private long timestamp;
    private List<WineRecommendationDto> recommendWineList;

    public ChatMessageDto(String role, String message) {
        this.role = role;
        this.message = message;
        this.timestamp = System.currentTimeMillis();
    }

    public ChatMessageDto(String role, String message, List<WineRecommendationDto> recommendWineList) {
        this.role = role;
        this.message = message;
        this.timestamp = System.currentTimeMillis();
        this.recommendWineList = recommendWineList;
    }
}
