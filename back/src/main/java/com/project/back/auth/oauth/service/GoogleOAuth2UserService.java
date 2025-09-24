package com.project.back.auth.oauth.service;

import com.project.back.auth.dto.GoogleTokenResponse;
import com.project.back.auth.dto.GoogleUserInfo;
import com.project.back.auth.dto.TokenResponseDto;
import com.project.back.auth.jwt.JwtTokenProvider;
import com.project.back.auth.repository.RefreshTokenRepository;
import com.project.back.common.domain.RefreshToken;
import com.project.back.common.domain.User;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import com.project.back.user.service.UserService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;

@Service
@RequiredArgsConstructor
@Slf4j
public class GoogleOAuth2UserService {

    private final JwtTokenProvider jwtTokenProvider;
    private final RefreshTokenRepository refreshTokenRepository;
    private final UserService userService;
    private final WebClient webClient;

    @Value("${spring.security.oauth2.client.registration.google.client-id}")
    private String clientId;

    @Value("${spring.security.oauth2.client.registration.google.client-secret}")
    private String clientSecret;

    @Value("${spring.security.oauth2.client.registration.google.redirect-uri}")
    private String redirectUri;

    @Value("${jwt.access-token.expiration}")
    private long accessTokenExpiration;

    @Value("${jwt.refresh-token.expiration}")
    private long refreshTokenExpiration;

    public TokenResponseDto authenticate(String code) {
        log.info("authenticate google login");
        String decodedCode = code;
        try {
            decodedCode = URLDecoder.decode(code, StandardCharsets.UTF_8);
        } catch (Exception e) {
            log.warn("Code decoding failed, using original: {}", e.getMessage());
        }
        try {
            // 1. Authorization code로 Google access token 받기
            GoogleTokenResponse googleTokenResponse = getGoogleAccessToken(decodedCode);

            // 2. Google access token으로 사용자 정보 받기
            GoogleUserInfo userInfo = getGoogleUserInfo(googleTokenResponse.getAccessToken());

            // 3. 기존 UserService의 upsertGoogleUser 메서드 활용
            User user = userService.upsertGoogleUser(
                    userInfo.getId(),  // sub
                    userInfo.getEmail(),
                    userInfo.getName(),
                    userInfo.getPicture(),
                    userInfo.isVerifiedEmail(),
                    googleTokenResponse.getAccessToken()  // OAuth access token
            );

            // 4. JWT 토큰 생성 - 기존 JwtTokenProvider 메서드 사용
            String accessToken = jwtTokenProvider.createAccessToken(
                    String.valueOf(user.getUuid()),  // userUuid를 String으로 변환
                    user.getEmail(),
                    user.getRole().name()
            );

            String refreshToken = jwtTokenProvider.createRefreshToken(
                    String.valueOf(user.getUuid())  // userUuid를 String으로 변환
            );

            // 5. Refresh token 저장
            refreshTokenRepository.save(RefreshToken.builder()
                    .userUuid(user.getUuid())
                    .token(refreshToken)
                    .expireAt(LocalDateTime.now().plus(refreshTokenExpiration, ChronoUnit.MILLIS))
                    .build());
            log.info("complete create accesstoken & refreshtoken");
            return TokenResponseDto.builder()
                    .accessToken(accessToken)
                    .refreshToken(refreshToken)
                    .tokenType("Bearer")
                    .expiresIn((int) (accessTokenExpiration / 1000))  // 밀리초를 초로 변환
                    .userUuid(user.getUuid())
                    .email(user.getEmail())
                    .name(user.getNickname())  // 기존처럼 nickname 사용
                    .role(user.getRole().name())
                    .build();

        } catch (BaseException e) {
            log.error("Google OAuth authentication failed", e);
            throw e;
        } catch (Exception e) {
            log.error("Unexpected error during Google OAuth authentication", e);
            throw new BaseException(BaseResponseStatus.OAUTH2_SERVER_ERROR);
        }
    }
    private GoogleTokenResponse getGoogleAccessToken(String code) {
        String tokenUrl = "https://oauth2.googleapis.com/token";

        // URL 디코딩 추가
        String decodedCode = code;
        try {
            decodedCode = URLDecoder.decode(code, StandardCharsets.UTF_8);
//            log.info("Original code: {}", code != null ? code.substring(0, Math.min(20, code.length())) + "..." : "NULL");
//            log.info("Decoded code: {}", decodedCode != null ? decodedCode.substring(0, Math.min(20, decodedCode.length())) + "..." : "NULL");
        } catch (Exception e) {
            log.warn("Code decoding failed, using original: {}", e.getMessage());
        }

        MultiValueMap<String, String> params = new LinkedMultiValueMap<>();
        params.add("client_id", clientId);
        params.add("client_secret", clientSecret);
        params.add("code", decodedCode);  // 디코딩된 코드 사용
        params.add("grant_type", "authorization_code");
        params.add("redirect_uri", redirectUri);

        // 디버그 로그
//        log.info("=== Google Token Request Debug ===");
//        log.info("Client ID: {}", clientId != null ? clientId.substring(0, Math.min(20, clientId.length())) + "..." : "NULL");
//        log.info("Client Secret exists: {}", clientSecret != null && !clientSecret.isEmpty());
//        log.info("Redirect URI: {}", redirectUri);

        try {
            GoogleTokenResponse response = webClient.post()
                    .uri(tokenUrl)
                    .contentType(MediaType.APPLICATION_FORM_URLENCODED)
                    .bodyValue(params)
                    .retrieve()
                    .onStatus(status -> !status.is2xxSuccessful(), clientResponse -> {
                        return clientResponse.bodyToMono(String.class)
                                .doOnNext(errorBody -> {
                                    log.error("=== Google OAuth Error Details ===");
                                    log.error("Status: {}", clientResponse.statusCode());
                                    log.error("Error Body: {}", errorBody);
                                    log.error("Headers: {}", clientResponse.headers().asHttpHeaders());
                                })
                                .then(Mono.error(new RuntimeException("Google OAuth Error: " + clientResponse.statusCode())));
                    })
                    .bodyToMono(GoogleTokenResponse.class)
                    .block();

            if (response == null || response.getAccessToken() == null) {
                throw new BaseException(BaseResponseStatus.OAUTH2_ACCESS_DENIED);
            }

            return response;
        } catch (Exception e) {
            log.error("Google token request failed: {}", e.getMessage(), e);
            String errorMessage = e.getMessage();
            if (errorMessage != null && errorMessage.contains("invalid_grant")) {
                // Authorization code 만료/재사용 등의 클라이언트 문제
                throw new BaseException(BaseResponseStatus.OAUTH2_INVALID_CODE); // 400 Bad Request
            } else if (errorMessage != null && errorMessage.contains("400")) {
                // 기타 클라이언트 요청 문제
                throw new BaseException(BaseResponseStatus.OAUTH2_INVALID_REQUEST); // 400 Bad Request
            } else {
                // 실제 서버 문제
                throw new BaseException(BaseResponseStatus.OAUTH2_SERVER_ERROR); // 500 Internal Server Error
            }
        }
    }

    private GoogleUserInfo getGoogleUserInfo(String accessToken) {
        String userInfoUrl = "https://www.googleapis.com/oauth2/v2/userinfo";

        try {
            GoogleUserInfo userInfo = webClient.get()
                    .uri(userInfoUrl)
                    .header("Authorization", "Bearer " + accessToken)
                    .retrieve()
                    .bodyToMono(GoogleUserInfo.class)
                    .block();

            if (userInfo == null || userInfo.getEmail() == null) {
                throw new BaseException(BaseResponseStatus.OAUTH2_UNKNOWN_ERROR);
            }

            return userInfo;
        } catch (Exception e) {
            log.error("Failed to get Google user info", e);
            throw new BaseException(BaseResponseStatus.OAUTH2_UNKNOWN_ERROR);
        }
    }



}