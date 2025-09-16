package com.project.back.common.domain;


import com.project.back.common.enums.Provider;
import com.project.back.common.enums.UserRole;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UuidGenerator;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.UUID;

@Entity
@Table(name = "users")
@Getter
@Setter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class User {

    @Id
    @UuidGenerator
    @Column(name = "uuid", columnDefinition = "BINARY(16)")
    private UUID uuid;

    @Column(name = "email", nullable = false, length = 200)
    private String email;

    @Column(name = "email_verified")  // OIDC 클레임
    private Boolean emailVerified;

    @Column(name = "birthday")
    private LocalDate birthday;

    @Column(name = "gender")
    private Boolean gender; // false: 여성, true: 남성, null: 미설정

    @Enumerated(EnumType.STRING)
    @Builder.Default
    @Column(name = "role", nullable = false, length = 20)
    private UserRole role = UserRole.USER;

    @Column(name = "nickname", length = 20)
    private String nickname;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;

    @Enumerated(EnumType.STRING)
    @Column(name = "provider", nullable = false)
    private Provider provider;

    // 구글 고유 ID(sub) 식별자
    @Column(name = "provider_sub", nullable = false, length = 64, unique = true)
    private String providerSub;

    @Column(name = "profile_img_url", length = 200)
    private String profileImgUrl;
}