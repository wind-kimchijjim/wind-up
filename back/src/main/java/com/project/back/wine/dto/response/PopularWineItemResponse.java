package com.project.back.wine.dto.response;

import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
@Builder
public class PopularWineItemResponse {
    private Long id;
    private String name;
    private Integer vintage;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal expertRating;
}
