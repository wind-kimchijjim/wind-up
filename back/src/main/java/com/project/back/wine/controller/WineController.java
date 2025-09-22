package com.project.back.wine.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineDetailResponse;
import com.project.back.wine.dto.response.WineListItemResponse;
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

        WineDetailResponse detail = wineService.getWineDetail(wineId, userUuid);

        return new BaseResponse<>(
                Map.of("wine", detail)
        );
    }
}
