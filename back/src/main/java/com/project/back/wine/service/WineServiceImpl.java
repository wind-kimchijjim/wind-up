package com.project.back.wine.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.project.back.common.domain.Wine;
import com.project.back.wine.dto.external.PopularExternalResponse;
import com.project.back.wine.dto.external.SimilarExternalResponse;
import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.PopularWineItemResponse;
import com.project.back.wine.dto.response.SimilarWine;
import com.project.back.wine.dto.response.WineDetailResponse;
import com.project.back.wine.dto.response.WineListItemResponse;
import com.project.back.wine.repository.WineLikeRepository;
import com.project.back.wine.repository.WineRepository;
import com.project.back.wine.repository.WineSpecifications;
import lombok.RequiredArgsConstructor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.Collections;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class WineServiceImpl implements WineService {

    private static final Logger logger = LoggerFactory.getLogger(WineServiceImpl.class);
    private final WineRepository wineRepository;
    private final WineLikeRepository wineLikeRepository;
    private final WebClient webClient;

    @Value("${python.service.url}")
    private String pythonServiceUrl;

    @Override
    public Page<WineListItemResponse> getWines(WineListRequest filter, int page, int size, String sort, UUID userUuid) {

        // 정렬 키 매핑
        Sort sortOption = switch (sort) {
            case "priceAsc" -> Sort.by("price").ascending();
            case "priceDesc" -> Sort.by("price").descending();
            case "ratingDesc" -> Sort.by("expertRating").descending();
            default -> throw new IllegalArgumentException("허용되지 않은 정렬 키입니다: " + sort);
        };

        Pageable pageable = PageRequest.of(page, size, sortOption);

        // Specification 생성
        var spec = WineSpecifications.withFilters(filter);

        // DB 조회
        Page<Wine> wines = wineRepository.findAll(spec, pageable);

        // 변환
        return wines.map(wine -> {
            boolean liked = (userUuid != null)
                    && wineLikeRepository.existsByUserUuidAndWineId(userUuid, wine.getId());
            return WineListItemResponse.from(wine, liked);
        });
    }

    @Override
    public WineDetailResponse getDetail(Long wineId, UUID userUuid) {
        Wine wine = wineRepository.findById(wineId)
                .orElseThrow(() -> new NoSuchElementException("해당 와인을 찾을 수 없습니다. id=" + wineId));

        boolean liked = (userUuid != null)
                && wineLikeRepository.existsByUserUuidAndWineId(userUuid, wine.getId());

        return WineDetailResponse.from(wine, liked);
    }

    @Override
    public List<SimilarWine> getSimilarTop5(Long wineId) {
        String jsonResponse = webClient.get()
                .uri(pythonServiceUrl + "/wine-recommendations/wines/{wineId}/similar", wineId)
                .retrieve()
                .bodyToMono(String.class)
                .block();

        logger.info("Python Server Response: {}", jsonResponse);

        ObjectMapper objectMapper = new ObjectMapper()
                .setPropertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE);

        SimilarExternalResponse pythonResponse;
        try {
            pythonResponse = objectMapper.readValue(jsonResponse, SimilarExternalResponse.class);
        } catch (JsonProcessingException e) {
            logger.error("Failed to parse python response", e);
            throw new RuntimeException("파이썬 응답 파싱 실패", e);
        }

        if (pythonResponse == null || pythonResponse.getNeighbors() == null) {
            return List.of();
        }

        return pythonResponse.getNeighbors().stream()
                .limit(5)
                .map(n -> {
                    var s = n.getSummary();
                    return SimilarWine.builder()
                            .id(s.getWineId())
                            .name(s.getName())
                            .price(s.getPrice())
                            .imgUrl(s.getImgUrl())
                            .type(s.getType())
                            .expertRating(s.getExpertRating())
                            .build();
                })
                .toList();
    }

    @Override
    public List<PopularWineItemResponse> getPopularWines() {
        List<PopularExternalResponse> extList = webClient.get()
                .uri(pythonServiceUrl + "/wine-recommendations/popular")
                .retrieve()
                .bodyToFlux(PopularExternalResponse.class)
                .collectList()
                .block();

        if (extList == null || extList.isEmpty()) {
            logger.info("Popular wines: external list is empty.");
            return Collections.emptyList();
        }

        return extList.stream()
                .map(e -> PopularWineItemResponse.builder()
                        .id(e.getWineId())
                        .name(e.getName())
                        .vintage(e.getVintage())
                        .type(e.getType())
                        .price(e.getPrice())
                        .imgUrl(e.getImgUrl())
                        .expertRating(e.getExpertRating())
                        .build())
                .toList();
    }
}
