package com.project.back.wine.service;

import com.project.back.wine.dto.response.WineItemResponse;
import com.project.back.wine.dto.response.WineLikeResponse;

import java.util.List;
import java.util.UUID;

public interface WineLikeService {
    WineLikeResponse like(Long wineId, UUID userUuid);

    WineLikeResponse unlike(Long wineId, UUID userUuid);

    List<WineItemResponse> getLikedWines(UUID userUuid);
}
