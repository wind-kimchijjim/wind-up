package com.project.back.chat.dto.response;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
public class WineRecommendationDto {
    private Integer rank;
    private Long wineId;
    private String name;
    private String type;
    private String vintage;
//    private String country;
//    private String region;
//    private String winery;
    private Double price;
    private Double rating;
//    private String abv;
//    private String description;
    private String imgUrl;
//    private String grapes;
//    private Double similarityScore;
//    private Double distance;
}

