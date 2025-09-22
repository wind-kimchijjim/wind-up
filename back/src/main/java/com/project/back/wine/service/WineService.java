package com.project.back.wine.service;

import com.project.back.wine.dto.request.WineListRequest;
import com.project.back.wine.dto.response.WineDetailResponse;
import com.project.back.wine.dto.response.WineListItemResponse;
import org.springframework.data.domain.Page;

import java.util.UUID;

public interface WineService {

    Page<WineListItemResponse> getWines(WineListRequest filter, int page, int size, String sort, UUID userUuid);

    WineDetailResponse getWineDetail(Long wineId, UUID userUuid);
}
