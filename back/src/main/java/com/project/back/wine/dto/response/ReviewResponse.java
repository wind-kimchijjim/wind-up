package com.project.back.wine.dto.response;

import com.project.back.common.domain.WineReview;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Getter
@Builder
public class ReviewResponse {
    private Long id;
    private String author;
    private BigDecimal rating;
    private String content;
    private LocalDateTime createdAt;
    private boolean mine;

    public static ReviewResponse from(WineReview r, String author, boolean isMine) {
        return ReviewResponse.builder()
                .id(r.getId())
                .author(author)
                .rating(r.getRating())
                .content(r.getContent())
                .createdAt(r.getCreatedAt())
                .mine(isMine)
                .build();
    }
}
