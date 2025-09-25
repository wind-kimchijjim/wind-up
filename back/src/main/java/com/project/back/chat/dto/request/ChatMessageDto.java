package com.project.back.chat.dto.request;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.project.back.chat.dto.response.WineRecommendationDto;
import lombok.*;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@JsonIgnoreProperties(ignoreUnknown = true)
public class ChatMessageDto {
    private Long messageId;
    private String role;
    private String content;
    private String timestamp;
    private List<WineRecommendationDto> recommendWineList;
    private static final DateTimeFormatter FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");


    public ChatMessageDto(String role, String content, Long messageId) {
        this.role = role;
        this.content = content;
        this.messageId = messageId;
        this.timestamp = LocalDateTime.now().format(FORMATTER);
    }

    public ChatMessageDto(String role, String content, List<WineRecommendationDto> recommendWineList, Long messageId) {
        this.role = role;
        this.content = content;
        this.messageId = messageId;
        this.timestamp = LocalDateTime.now().format(FORMATTER);
        this.recommendWineList = recommendWineList;
    }
}
