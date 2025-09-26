package com.project.back.wine.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.wine.dto.request.ReviewWriteRequest;
import com.project.back.wine.dto.response.WineDetailReviewItemResponse;
import com.project.back.wine.service.WineReviewService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.UUID;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/wines/{wineId}/reviews")
public class WineReviewController {

    private final WineReviewService wineReviewService;

    @GetMapping()
    public BaseResponse<List<WineDetailReviewItemResponse>> getAllReviews(
            @PathVariable Long wineId,
            @RequestParam(defaultValue = "latest") String sort,
            @AuthenticationPrincipal CustomPrincipal user
            ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        List<WineDetailReviewItemResponse> result = wineReviewService.getAllReviews(wineId, sort, userUuid);

        return new BaseResponse<>(result);
    }

    @PostMapping
    public BaseResponse<WineDetailReviewItemResponse> createReview(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long wineId,
            @RequestBody ReviewWriteRequest request
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        WineDetailReviewItemResponse result = wineReviewService.create(userUuid, wineId, request);

        return new BaseResponse<>(result);
    }

    @PutMapping("/{reviewId}")
    public BaseResponse<WineDetailReviewItemResponse> updateReview(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long wineId,
            @PathVariable Long reviewId,
            @RequestBody ReviewWriteRequest request
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        WineDetailReviewItemResponse result = wineReviewService.update(userUuid, reviewId, request);

        return new BaseResponse<>(result);
    }

    @DeleteMapping("/{reviewId}")
    public BaseResponse<Void> deleteReview(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long reviewId
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        wineReviewService.delete(userUuid, reviewId);

        return new BaseResponse<>();
    }
}
