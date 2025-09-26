package com.project.back.wine.repository;

import com.project.back.common.domain.WineReview;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.UUID;

public interface WineReviewRepository extends JpaRepository<WineReview, Long>, JpaSpecificationExecutor<WineReview> {

    Page<WineReview> findByWineId(Long wineId, Pageable pageable);

    long countByUserUuid(UUID userUuid);

    List<WineReview> findByUserUuid(UUID userUuid);

    boolean existsByUserUuidAndWineId(UUID userUuid, Long wineId);

    @Query("""
        select r, u.nickname
        from WineReview r
        join User u on u.uuid = r.userUuid
        where r.wineId = :wineId
        """)
    List<Object[]> findReviewsWithNickname(Long wineId);
}
