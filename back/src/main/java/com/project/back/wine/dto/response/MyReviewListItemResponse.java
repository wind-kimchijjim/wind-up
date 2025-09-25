package com.project.back.wine.dto.response;

import com.project.back.common.domain.WineReview;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Getter
@Builder
public class MyReviewListItemResponse {
    private Long id;
    private Long wineId;
    private String wineName;
    private BigDecimal rating;
    private String content;
    private LocalDateTime createdAt;

    public static MyReviewListItemResponse from(WineReview r, String wineName) {
        return MyReviewListItemResponse.builder()
                .id(r.getId())
                .wineId(r.getWineId())
                .wineName(wineName)
                .rating(r.getRating())
                .content(r.getContent())
                .createdAt(r.getCreatedAt())
                .build();
    }
}
