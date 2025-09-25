package com.project.back.wine.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.wine.dto.request.ReviewCreateRequest;
import com.project.back.wine.dto.response.WineDetailReviewItemResponse;
import com.project.back.wine.service.WineReviewService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/wines/{wineId}/reviews")
public class WineReviewController {

    private final WineReviewService wineReviewService;

    @PostMapping
    public BaseResponse<WineDetailReviewItemResponse> createReview(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long wineId,
            @RequestBody ReviewCreateRequest request
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        WineDetailReviewItemResponse result = wineReviewService.create(userUuid, wineId, request);

        return new BaseResponse<>(result);
    }
}
