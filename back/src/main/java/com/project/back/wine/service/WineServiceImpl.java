package com.project.back.wine.service;

import com.project.back.common.domain.Wine;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineListItemResponse;
import com.project.back.wine.repository.WineRepository;
import com.project.back.wine.repository.WineSpecifications;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class WineServiceImpl implements WineService {

    private final WineRepository wineRepository;

    @Override
    public Page<WineListItemResponse> getWines(WineListRequest filter, int page, int size, String sort) {

        // 1. 정렬 키 매핑
        Sort sortOption = switch (sort) {
            case "priceAsc" -> Sort.by("price").ascending();
            case "priceDesc" -> Sort.by("price").descending();
            case "ratingDesc" -> Sort.by("expertRating").descending();
            default -> throw new IllegalArgumentException("허용되지 않은 정렬 키입니다: " + sort);
        };

        Pageable pageable = PageRequest.of(page, size, sortOption);

        // 2. Specification 생성
        var spec = WineSpecifications.withFilters(filter);

        // 3. DB 조회
        Page<Wine> wines = wineRepository.findAll(spec, pageable);

        // 4. Entity → DTO 변환
        return wines.map(wine -> WineListItemResponse.from(wine, false)); // liked는 false 고정
    }
}
