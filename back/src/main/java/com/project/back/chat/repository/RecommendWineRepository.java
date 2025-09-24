package com.project.back.chat.repository;

import com.project.back.common.domain.RecommendWine;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RecommendWineRepository extends JpaRepository<RecommendWine, Long> {
}
