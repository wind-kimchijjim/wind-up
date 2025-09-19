package com.project.back.common.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "recommend_wines")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class RecommendWine {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "chat_message_id", nullable = false)
    private Long chatMessageId;

    @Column(name = "user_uuid", nullable = false, columnDefinition = "BINARY(16)")
    private UUID userUuid;

    @Column(name = "wine_id", nullable = false)
    private Long wineId;

    @CreationTimestamp
    @Column(name = "created_at")
    private LocalDateTime createdAt;
}
