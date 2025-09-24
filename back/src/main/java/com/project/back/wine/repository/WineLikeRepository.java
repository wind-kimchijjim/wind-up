package com.project.back.wine.repository;

import com.project.back.common.domain.WineLike;
import com.project.back.wine.dto.response.WineItemResponse;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface WineLikeRepository extends JpaRepository<WineLike, Long> {

    boolean existsByUserUuidAndWineId(UUID userUuid, Long wineId);

    @Query("select wl.wineId from WineLike wl where wl.userUuid = :userUuid")
    List<Long> findWineIdsByUserUuid(UUID userUuid);

    Optional<WineLike> findByUserUuidAndWineId(UUID userUuid, Long wineId);

    long countByUserUuid(UUID userUuid);

    @Query("""
        select
            w.id   as id,
            w.name as name,
            w.vintage as vintage,
            w.type as type,
            w.price as price,
            w.imgUrl as imgUrl,
            w.expertRating as expertRating
        from WineLike wl
        join Wine w on w.id = wl.wineId
        where wl.userUuid = :userUuid
        order by wl.createdAt desc
        """)
    List<WineItemResponse> findRecentLikedWines(@Param("userUuid") UUID userUuid, Pageable pageable);

}
