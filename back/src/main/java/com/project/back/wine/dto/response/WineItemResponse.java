package com.project.back.wine.dto.response;

import com.project.back.common.domain.Wine;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
@Builder
public class WineItemResponse {
    private Long id;
    private String name;
    private Integer vintage;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal expertRating;

    public static WineItemResponse from(Wine wine) {
        return WineItemResponse.builder()
                .id(wine.getId())
                .name(wine.getName())
                .vintage(wine.getVintage())
                .type(wine.getType())
                .price(wine.getPrice())
                .imgUrl(wine.getImgUrl())
                .expertRating(wine.getExpertRating())
                .build();
    }
}
