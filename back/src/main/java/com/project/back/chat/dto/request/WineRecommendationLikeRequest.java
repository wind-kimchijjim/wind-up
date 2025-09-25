package com.project.back.chat.dto.request;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import lombok.*;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class WineRecommendationLikeRequest {
    @NotNull(message = "messageId 필수입니다")
    @Positive(message = "messageId 양수여야 합니다")
    Long messageId;

    @NotNull(message = "isLike는 필수입니다.")
    Boolean isLike;
}
