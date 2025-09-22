package com.project.back.wine.dto.response;

import com.project.back.common.domain.Wine;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
@Builder
public class WineListItemResponse {
    private Long id;
    private String name;
    private Integer vintage;
    private String country;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal abv;
    private BigDecimal expertRating;
    private Boolean liked;

    /** 엔티티 → DTO 변환 메서드 */
    public static WineListItemResponse from(Wine wine, boolean liked) {
        return WineListItemResponse.builder()
                .id(wine.getId())
                .name(wine.getName())
                .vintage(wine.getVintage())
                .country(wine.getCountry())
                .type(wine.getType())
                .price(wine.getPrice())
                .imgUrl(wine.getImgUrl())
                .abv(wine.getAbv())
                .expertRating(wine.getExpertRating())
                .liked(liked) // 추후 수정
                .build();
    }
}
