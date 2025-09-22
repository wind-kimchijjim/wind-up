package com.project.back.chat.dto.request;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.project.back.chat.dto.response.WineRecommendationDto;
import lombok.*;

import java.util.List;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@JsonIgnoreProperties(ignoreUnknown = true)
public class ChatMessageDto {
    private String role;
    private String content;
    private long timestamp;
    private List<WineRecommendationDto> recommendWineList;

    public ChatMessageDto(String role, String content) {
        this.role = role;
        this.content = content;
        this.timestamp = System.currentTimeMillis();
    }

    public ChatMessageDto(String role, String content, List<WineRecommendationDto> recommendWineList) {
        this.role = role;
        this.content = content;
        this.timestamp = System.currentTimeMillis();
        this.recommendWineList = recommendWineList;
    }
}
