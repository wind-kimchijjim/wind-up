package com.project.back.chat.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ClientWineRecommendationResponse {
    private String aiResponse;
    private Boolean needsWineRecommendation;
    private List<WineRecommendationDto> wineRecommendations;
    private Integer recommendationCount;
}
