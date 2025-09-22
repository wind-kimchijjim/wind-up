package com.project.back.wine.service;

import com.project.back.common.domain.Wine;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineDetailResponse;
import com.project.back.wine.dto.response.WineListItemResponse;
import com.project.back.wine.repository.WineLikeRepository;
import com.project.back.wine.repository.WineRepository;
import com.project.back.wine.repository.WineSpecifications;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

import java.util.NoSuchElementException;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class WineServiceImpl implements WineService {

    private final WineRepository wineRepository;
    private final WineLikeRepository wineLikeRepository;

    @Override
    public Page<WineListItemResponse> getWines(WineListRequest filter, int page, int size, String sort, UUID userUuid) {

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

        // 4. 변환
        return wines.map(wine -> {
            boolean liked = (userUuid != null)
                    && wineLikeRepository.existsByUserUuidAndWineId(userUuid, wine.getId());
            return WineListItemResponse.from(wine, liked);
        });
    }

    @Override
    public WineDetailResponse getWineDetail(Long wineId, UUID userUuid) {
        Wine wine = wineRepository.findById(wineId)
                .orElseThrow(() -> new NoSuchElementException("해당 와인을 찾을 수 없습니다."));

        boolean liked = (userUuid != null)
                && wineLikeRepository.existsByUserUuidAndWineId(userUuid, wine.getId());

        return WineDetailResponse.from(wine, liked);
    }
}
