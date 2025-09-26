package com.project.back.user.dto;

import com.project.back.common.domain.User;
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
    private String profileImgUrl;

    private long likeCount;
    private long reviewCount;

    private List<WineItemResponse> recentLikedWines;

    public static UserProfileResponse from(
            User user,
            long likeCount,
            long reviewCount,
            List<WineItemResponse> recentLikedWines
    ) {
        return UserProfileResponse.builder()
                .uuid(user.getUuid())
                .nickname(user.getNickname())
                .email(user.getEmail())
                .profileImgUrl(user.getProfileImgUrl())
                .likeCount(likeCount)
                .reviewCount(reviewCount)
                .recentLikedWines(recentLikedWines)
                .build();
    }
}
