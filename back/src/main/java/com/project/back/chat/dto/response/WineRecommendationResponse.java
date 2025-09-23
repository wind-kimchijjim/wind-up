package com.project.back.chat.dto.response;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

@Data
@NoArgsConstructor
@AllArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
public class WineRecommendationResponse {
    private String intent;
    private ExtractedPreferencesDto extractedPreferences;
    private String aiResponse;
    private Boolean needsWineRecommendation;
    private List<WineRecommendationDto> wineRecommendations;
    private Integer recommendationCount;
}
