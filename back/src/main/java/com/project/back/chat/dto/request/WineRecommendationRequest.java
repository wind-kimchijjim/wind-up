package com.project.back.chat.dto.request;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.*;

import java.util.List;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@JsonIgnoreProperties(ignoreUnknown = true)
public class WineRecommendationRequest {
    @NotNull(message = "메시지는 필수입니다")
    @NotBlank(message = "메시지는 공백일 수 없습니다")
    String message;
    List<ChatMessageDto> context;
}
