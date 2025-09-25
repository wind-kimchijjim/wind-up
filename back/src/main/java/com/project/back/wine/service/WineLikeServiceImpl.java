package com.project.back.wine.service;

import com.project.back.common.domain.WineLike;
import com.project.back.wine.dto.response.WineItemResponse;
import com.project.back.wine.dto.response.WineLikeResponse;
import com.project.back.wine.repository.WineLikeRepository;
import com.project.back.wine.repository.WineRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class WineLikeServiceImpl implements WineLikeService {

    private final WineRepository wineRepository;
    private final WineLikeRepository wineLikeRepository;

    @Override
    @Transactional
    public WineLikeResponse like(Long wineId, UUID userUuid) {
        wineRepository.findById(wineId).orElseThrow(() -> new IllegalArgumentException("존재하지 않는 와인입니다. id=" + wineId));

        if (!wineLikeRepository.existsByUserUuidAndWineId(userUuid, wineId)) {
            wineLikeRepository.save(new WineLike(null, userUuid, wineId, null));
        }

        return WineLikeResponse.from(wineId, true);
    }

    @Override
    public WineLikeResponse unlike(Long wineId, UUID userUuid) {
        wineRepository.findById(wineId).orElseThrow(() -> new IllegalArgumentException("존재하지 않는 와인입니다. id=" + wineId));

        wineLikeRepository.findByUserUuidAndWineId(userUuid, wineId)
                .ifPresent(wineLikeRepository::delete);

        return WineLikeResponse.from(wineId, false);
    }

    @Override
    public List<WineItemResponse> getLikedWines(UUID userUuid) {
        List<Long> likedWineIds = wineLikeRepository.findWineIdsByUserUuid(userUuid);

        return wineRepository.findAllById(likedWineIds).stream()
                .map(WineItemResponse::from)
                .toList();
    }
}
