package com.project.back.user.dto;

import com.project.back.wine.dto.response.WineItemResponse;
import lombok.Builder;
import lombok.Getter;

import java.util.List;
import java.util.UUID;

@Getter
@Builder
public class UserProfileResponse {
    private UUID uuid;
    private String nickname;
    private String email;
    private String imgUrl;

    private long likeCount;
    private long reviewCount;

    private List<WineItemResponse> recentLikedWines;
}
