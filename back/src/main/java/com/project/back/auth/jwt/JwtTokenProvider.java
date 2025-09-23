package com.project.back.auth.jwt;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.enums.UserRole;
import com.project.back.common.exception.BaseException;
import io.jsonwebtoken.Claims;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.UUID;

@Component
@RequiredArgsConstructor
public class JwtTokenProvider {
    private final JwtUtil jwtUtil;

    @Value("${jwt.access-token.expiration}")
    private long accessTokenExpiration;

    @Value("${jwt.refresh-token.expiration}")
    private long refreshTokenExpiration;

    public String createAccessToken(String userUuid, String email, String role) {
        Map<String, Object> claims = Map.of("userUuid", userUuid,
                "email", email,
                "role", role,
                "type", "access");
        return jwtUtil.generateToken(claims, email, accessTokenExpiration);
    }
    public String createRefreshToken(String userUuid) {
        Map<String, Object> claims = Map.of(
                "userUuid", userUuid,
                "type", "refresh"
        );
        return jwtUtil.generateToken(claims, userUuid, refreshTokenExpiration);
    }

    // Spring Security Authentication 생성
    public Authentication getAuthentication(String token) {
        if (!validateToken(token)) {
            throw new BaseException(BaseResponseStatus.WRONG_JWT_TOKEN);
        }

        Claims claims = jwtUtil.parseToken(token);
        String userId = claims.get("userUuid", String.class);
        String email = claims.get("email", String.class);
        String role = claims.get("role", String.class);
        String name = claims.get("name", String.class);

        CustomPrincipal principal = new CustomPrincipal(
                UUID.fromString(userId),
                email,
                UserRole.valueOf(role),
                name
        );

        return new UsernamePasswordAuthenticationToken(principal, null, principal.getAuthorities());
    }

    // 토큰 검증
    public boolean validateToken(String token) {
        try {
            Claims claims = jwtUtil.parseToken(token);
            String tokenType = claims.get("type", String.class);

            // access 토큰만 API 인증에 사용 가능
            return "access".equals(tokenType) && jwtUtil.isTokenValid(token);
        } catch (Exception e) {
            return false;
        }
    }

    // 토큰에서 사용자 ID 추출
    public String getUserId(String token) {
        Claims claims = jwtUtil.parseToken(token);
        return claims.get("userUuid", String.class);  // userId -> userUuid로 변경
    }

}
