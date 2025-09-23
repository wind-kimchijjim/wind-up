package com.project.back.wine.dto.response;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

@Getter
@AllArgsConstructor
@NoArgsConstructor
@Builder
public class SimilarWine {
    private Long id;
    private String name;
    private Integer vintage;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal expertRating;
}
