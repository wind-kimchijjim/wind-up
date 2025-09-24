package com.project.back.wine.repository;

import com.project.back.common.domain.WineLike;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.UUID;

public interface WineLikeRepository extends JpaRepository<WineLike, Long> {

    boolean existsByUserUuidAndWineId(UUID userUuid, Long wineId);
}
