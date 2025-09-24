package com.project.back.wine.service;

import java.util.UUID;

public interface WineLikeService {
    Object like(Long wineId, UUID userUuid);
}
