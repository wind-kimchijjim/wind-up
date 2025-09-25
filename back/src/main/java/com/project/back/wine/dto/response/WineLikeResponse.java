package com.project.back.wine.dto.response;

import lombok.Builder;
import lombok.Getter;

@Getter
@Builder
public class WineLikeResponse {
    private Long wineId;
    private boolean liked;

    public static WineLikeResponse from(Long wineId, boolean liked) {
        return WineLikeResponse.builder()
                .wineId(wineId)
                .liked(liked)
                .build();
    }
}
