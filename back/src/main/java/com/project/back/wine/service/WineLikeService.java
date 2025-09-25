package com.project.back.wine.service;

import com.project.back.wine.dto.response.WineLikeResponse;

import java.util.UUID;

public interface WineLikeService {
    WineLikeResponse like(Long wineId, UUID userUuid);

    WineLikeResponse unlike(Long wineId, UUID userUuid);

}
