package com.project.back.chat.repository;

import com.project.back.common.domain.Conversation;
import jakarta.transaction.Transactional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

public interface ConversationRepository extends JpaRepository<Conversation, Long> {
    List<Conversation> findAllByUserUuidOrderByUpdatedAtDesc(UUID userId);
    Optional<Conversation> findBySessionId(UUID sessionId);

    @Modifying
    @Transactional
    int deleteByUserUuidAndSessionId(UUID userUuid, String sessionId);
}
