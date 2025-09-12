package com.project.back.auth.dto;

import lombok.Builder;
import lombok.Getter;
import lombok.RequiredArgsConstructor;

import java.util.UUID;

/**
 * @param tokenType        "Bearer"
 * @param expiresIn        토큰 만료 정보 Access Token 만료까지 남은 시간(초)
 * @param refreshExpiresIn Refresh Token 만료까지 남은 시간(초) - 선택적
 * @param userUuid         사용자 정보
 */
@Getter
@Builder
@RequiredArgsConstructor
public record TokenResponseDto(String accessToken, String refreshToken, String tokenType, int expiresIn,
                               long refreshExpiresIn, UUID userUuid, String email, String name, String role) {
    public static TokenResponseDto ofAccessOnly(String accessToken, int expiresIn,
                                                UUID userId, String email, String name, String role) {
        return TokenResponseDto.builder()
                .accessToken(accessToken)
                .tokenType("Bearer")
                .expiresIn(expiresIn)
                .userUuid(userId)
                .email(email)
                .name(name)
                .role(role)
                .build();
    }
}
