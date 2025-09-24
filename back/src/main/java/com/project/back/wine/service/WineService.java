package com.project.back.wine.service;

import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineItemResponse;
import com.project.back.wine.dto.response.SimilarWine;
import com.project.back.wine.dto.response.WineDetailResponse;
import com.project.back.wine.dto.response.WineListItemResponse;
import org.springframework.data.domain.Page;

import java.util.List;
import java.util.UUID;

public interface WineService {

    Page<WineListItemResponse> getWines(WineListRequest filter, int page, int size, String sort, UUID userUuid);

    WineDetailResponse getDetail(Long wineId, UUID userUuid);

    List<SimilarWine> getSimilarTop5(Long wineId);

    List<WineItemResponse> getPopularWines();

    List<WineItemResponse> getRecommendations(UUID userUuid);
}
