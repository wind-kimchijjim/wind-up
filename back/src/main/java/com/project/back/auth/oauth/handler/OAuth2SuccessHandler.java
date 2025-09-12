package com.project.back.auth.oauth.handler;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.project.back.auth.dto.TokenResponseDto;
import com.project.back.auth.jwt.JwtTokenProvider;
import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.auth.repository.RefreshTokenRepository;
import com.project.back.common.domain.RefreshToken;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import com.project.back.user.repository.UserRepository;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.core.Authentication;
import org.springframework.security.web.authentication.AuthenticationSuccessHandler;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;

@Component
@Slf4j
@RequiredArgsConstructor
public class OAuth2SuccessHandler implements AuthenticationSuccessHandler {
    private final JwtTokenProvider jwtTokenProvider;
    private final ObjectMapper objectMapper;
    private final RefreshTokenRepository refreshTokenRepository;

    @Value("${jwt.access-token.expiration}")
    private long accessTokenExpiration;

    @Value("${jwt.refresh-token.expiration}")
    private long refreshTokenExpiration;

    @Override
    public void onAuthenticationSuccess(HttpServletRequest request,
                                        HttpServletResponse response,
                                        Authentication authentication) throws IOException, ServletException {
        log.info("Oauth2 authentication success");

        try {
            CustomPrincipal principal = (CustomPrincipal)  authentication.getPrincipal();
            // accessToken 생성
            String accessToken = jwtTokenProvider.createAccessToken(
                    String.valueOf(principal.getUserUuid()),
                    principal.getEmail(),
                    principal.getRole().name()
            );
            // refreshToken 생성
            // TODO: refreshToken db에 저장해야 함. => handler에서 해야 하나 jwtTokenProvider에서 해야 하나.
            String refreshToken = jwtTokenProvider.createRefreshToken(String.valueOf(principal.getUserUuid()));

            refreshTokenRepository.save(RefreshToken.builder()
                            .token(refreshToken)
                            .expireAt(LocalDateTime.now().plus(refreshTokenExpiration, ChronoUnit.MILLIS))
                    .build());

            TokenResponseDto tokenResponse = TokenResponseDto.builder()
                    .accessToken(accessToken)
                    .refreshToken(refreshToken)
                    .tokenType("Bearer")
                    .expiresIn((int)accessTokenExpiration) // 1시간 (초 단위)
                    .userUuid(principal.getUserUuid())
                    .email(principal.getEmail())
                    .name(principal.getName())
                    .role(principal.getRole().name())
                    .build();

            String jsonResponse = objectMapper.writeValueAsString(tokenResponse);
            response.getWriter().write(jsonResponse);
            log.info("JWT token issued successfully for user: {}", principal.getEmail());
        } catch (Exception e) {
            log.error("Error occurred during OAuth2 success handling", e);
            response.setStatus(HttpServletResponse.SC_INTERNAL_SERVER_ERROR);
            response.setContentType("application/json;charset=UTF-8");
            BaseException exception = new BaseException(BaseResponseStatus.OAUTH2_SUCCESS_HANDLER_ERROR);
            response.getWriter().write(objectMapper.writeValueAsString(exception));
        }
    }
}
