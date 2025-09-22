package com.project.back.wine.dto.response;

import com.project.back.common.domain.Wine;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
@Builder
public class WineDetailResponse {

    private Long id;
    private String name;
    private Integer vintage;
    private String winery;
    private String country;
    private String region;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal abv;
    private String description;
    private BigDecimal expertRating;

    private Integer sweet;
    private Integer acidic;
    private Integer tannic;
    private Integer bold;
    private Integer fizzy;

    private String notes;
    private String pairings;
    private String grapes;

    private boolean liked;

    public static WineDetailResponse from(Wine w, boolean liked) {
        return WineDetailResponse.builder()
                .id(w.getId())
                .name(w.getName())
                .vintage(w.getVintage())
                .winery(w.getWinery())
                .country(w.getCountry())
                .region(w.getRegion())
                .type(w.getType())
                .price(w.getPrice())
                .imgUrl(w.getImgUrl())
                .abv(w.getAbv())
                .description(w.getDescription())
                .expertRating(w.getExpertRating())
                .sweet(w.getSweet())
                .acidic(w.getAcidic())
                .tannic(w.getTannic())
                .bold(w.getBold())
                .fizzy(w.getFizzy())
                .notes(w.getNotes())
                .pairings(w.getPairings())
                .grapes(w.getGrapes())
                .liked(liked)
                .build();
    }
}
