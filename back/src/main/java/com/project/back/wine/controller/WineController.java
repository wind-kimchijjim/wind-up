package com.project.back.wine.controller;

import com.project.back.common.entity.BaseResponse;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineListItemResponse;
import com.project.back.wine.service.WineService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/wines")
public class WineController {

    private final WineService wineService;

    @PostMapping
    public BaseResponse<Map<String, Object>> getWines(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "10") int size,
            @RequestParam(defaultValue = "ratingDesc") String sort,
            @Valid @RequestBody WineListRequest filter
    ) {
        Page<WineListItemResponse> result = wineService.getWines(filter, page, size, sort);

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
}
