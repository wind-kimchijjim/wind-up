package com.project.back.wine.dto.external;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
public class PopularExternalResponse {
    @JsonProperty("wine_id")
    private Long wineId;
    private String name;
    private String type;
    private Integer price;

    @JsonProperty("expert_rating")
    private BigDecimal expertRating;

    private Integer vintage;

    @JsonProperty("img_url")
    private String imgUrl;
}
