package com.project.back.wine.dto.response;

import com.project.back.common.domain.WineReview;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.UUID;

@Getter
@Builder
public class ReviewResponse {
    private Long id;

    private Long wineId;
    private String wineName;

    private UUID userUuid;
    private String author;

    private boolean mine;

    private BigDecimal rating;
    private String content;
    private LocalDateTime createdAt;

    public static ReviewResponse from(WineReview r, String wineName, String author, boolean isMine) {
        return ReviewResponse.builder()
                .id(r.getId())
                .wineId(r.getWineId())
                .wineName(wineName)
                .userUuid(r.getUserUuid())
                .author(author)
                .mine(isMine)
                .rating(r.getRating())
                .content(r.getContent())
                .createdAt(r.getCreatedAt())
                .build();
    }
}
