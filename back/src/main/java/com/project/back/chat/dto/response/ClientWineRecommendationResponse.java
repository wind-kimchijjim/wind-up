package com.project.back.chat.dto.response;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
public class ClientWineRecommendationResponse {
    private Long questionId;
    private Long messageId;
    private String aiResponse;
    private Boolean needsWineRecommendation;
    private List<WineRecommendationDto> wineRecommendations;
    private Integer recommendationCount;
}
