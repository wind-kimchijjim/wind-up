package com.project.back.wine.dto.response;

import com.project.back.common.domain.WineReview;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Getter
@Builder
public class WineDetailReviewItemResponse {
    private Long id;
    private String author;
    private boolean mine;
    private BigDecimal rating;
    private String content;
    private LocalDateTime createdAt;

    public static WineDetailReviewItemResponse from(WineReview r, String author, boolean isMine) {
        return WineDetailReviewItemResponse.builder()
                .id(r.getId())
                .author(author)
                .mine(isMine)
                .rating(r.getRating())
                .content(r.getContent())
                .createdAt(r.getCreatedAt())
                .build();
    }
}
