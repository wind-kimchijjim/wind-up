package com.project.back.wine.repository;

import com.project.back.common.domain.WineLike;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface WineLikeRepository extends JpaRepository<WineLike, Long> {

    boolean existsByUserUuidAndWineId(UUID userUuid, Long wineId);

    @Query("select wl.wineId from WineLike wl where wl.userUuid = :userUuid")
    List<Long> findWineIdsByUserUuid(UUID userUuid);

    Optional<WineLike> findByUserUuidAndWineId(UUID userUuid, Long wineId);
}
