package com.project.back.wine.service;

import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.UUID;

@Service
@RequiredArgsConstructor
public class WineLikeServiceImpl implements WineLikeService {

    @Override
    @Transactional
    public Object like(Long wineId, UUID userUuid) {
        wineRepository.findById(wineId).orElseThrow(() -> new IllegalArgumentException("존재하지 않는 와인입니다. id=" + wineId));
        if (!wineLikeRepository.existsByUserUuidAndWineId(userUuid, wineId)) {
            wineLikeRepository.save(new WineLike(null, userUuid, wineId, null));
        }
        long count = wineLikeRepository.countByWineId(wineId);
        return Map.of("wineId", wineId, "liked", true, "count", count);
    }
}
