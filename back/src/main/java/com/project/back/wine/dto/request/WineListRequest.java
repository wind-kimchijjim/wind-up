package com.project.back.wine.dto.request;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.util.List;

@Getter
@Setter
public class WineListRequest {

    private String query; // 검색어

    private List<@NotBlank String> type; // 종류 목록

    @Valid
    private PriceRange price; // 가격 범위

    @Valid
    private Taste taste; // 맛

    private BigDecimal expertRating; // 전문가 평점 최저

    private List<@NotBlank String> countries; // 나라 목록

    @Getter @Setter
    public static class PriceRange {
        @Min(0) private Integer min;
        @Min(0) private Integer max;
    }

    @Getter @Setter
    public static class Taste { // 20, 40, 60, 80, 100
        @Min(20) @Max(100) private Integer sweet;
        @Min(20) @Max(100) private Integer acidic;
        @Min(20) @Max(100) private Integer tannic;
        @Min(20) @Max(100) private Integer bold;
    }
}
