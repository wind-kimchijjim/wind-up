package com.project.back.wine.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineListItemResponse;
import com.project.back.wine.service.WineReviewService;
import com.project.back.wine.service.WineService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.UUID;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/wines")
public class WineController {

    private final WineService wineService;
    private final WineReviewService wineReviewService;

    @PostMapping
    public BaseResponse<Map<String, Object>> getWines(
            @AuthenticationPrincipal CustomPrincipal user,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(defaultValue = "ratingDesc") String sort,
            @Valid @RequestBody WineListRequest filter
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        Page<WineListItemResponse> result = wineService.getWines(filter, page, size, sort, userUuid);

        Map<String, Object> responseData = Map.of(
                "content", result.getContent(),
                "page", Map.of(
                        "page", result.getNumber(),
                        "size", result.getSize(),
                        "totalElements", result.getTotalElements(),
                        "totalPages", result.getTotalPages(),
                        "sort", sort
                )
        );

        return new BaseResponse<>(responseData);
    }

    @GetMapping("/{wineId}")
    public BaseResponse<Map<String, Object>> getWineDetail(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long wineId
    ) {
        UUID userUuid = (user != null) ? user.getUserUuid() : null;

        Map<String, Object> responseData = Map.of(
                "wine", wineService.getDetail(wineId, userUuid),
                "similar", wineService.getSimilarTop5(wineId),
                "reviews", wineReviewService.getList(wineId, 0, 10, "recentDesc", userUuid
                )
        );

        return new BaseResponse<>(responseData);
    }

    @GetMapping("/popular")
    public BaseResponse<Map<String, Object>> getPopular() {

        Map<String, Object> responseData = Map.of(
                "wines", wineService.getPopularWines()
        );

        return new BaseResponse<>(responseData);
    }

    @GetMapping("/recommendations")
    public BaseResponse<Map<String, Object>> getLikedWineRecommendations(
            @AuthenticationPrincipal CustomPrincipal user
    ) {
        if (user == null) {
            return new BaseResponse<>(BaseResponseStatus.NO_SIGN_IN);
        }

        UUID userUuid = user.getUserUuid();

        Map<String, Object> responseData = Map.of(
                "wines", wineService.getRecommendations(userUuid)
        );

        return new BaseResponse<>(responseData);
    }
}
