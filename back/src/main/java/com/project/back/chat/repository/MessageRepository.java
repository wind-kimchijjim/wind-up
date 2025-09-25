package com.project.back.chat.repository;

import com.project.back.common.domain.Message;
import io.lettuce.core.dynamic.annotation.Param;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import org.springframework.data.domain.Pageable;
import java.util.List;
import java.util.UUID;

public interface MessageRepository extends JpaRepository<Message, Long> {
    // 첫 페이지용 - 최신 메시지부터 limit개
    @Query("SELECT m FROM Message m WHERE m.conversationId = :conversationId ORDER BY m.createdAt DESC")
    List<Message> findTopByConversationIdOrderByCreatedAtDesc(
            @Param("conversationId") UUID conversationId,
            Pageable pageable
    );

    // cursor 이후 메시지들 조회
    @Query("SELECT m FROM Message m WHERE m.conversationId = :conversationId AND m.id < :cursor ORDER BY m.createdAt DESC")
    List<Message> findByConversationIdAndIdLessThanOrderByCreatedAtDesc(
            @Param("conversationId") UUID conversationId,
            @Param("cursor") Long cursor,
            Pageable pageable
    );
}
