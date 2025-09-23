package com.project.back.auth.oauth.controller;

import com.project.back.auth.dto.GoogleLoginRequest;
import com.project.back.auth.dto.TokenResponseDto;
import com.project.back.auth.jwt.JwtTokenProvider;
import com.project.back.auth.oauth.service.GoogleOAuth2UserService;
import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import com.project.back.user.service.UserService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.UUID;

@RestController
@RequestMapping("/api/v1/auth")
@RequiredArgsConstructor
@Slf4j
public class AuthController {
    private final UserService userService;
    private final JwtTokenProvider jwtTokenProvider;
    private final GoogleOAuth2UserService googleOAuthService;

    @PostMapping("/google")
    public ResponseEntity<TokenResponseDto> googleLogin(@RequestBody GoogleLoginRequest request) {
        try {
            TokenResponseDto tokenResponse = googleOAuthService.authenticate(request.getCode());
            return ResponseEntity.ok(tokenResponse);
        } catch (Exception e) {
            log.error("Google OAuth login failed", e);
            throw new BaseException(BaseResponseStatus.OAUTH2_SERVER_ERROR);
        }
    }

    @PostMapping("/logout")
    public BaseResponse<?> logout(@AuthenticationPrincipal CustomPrincipal user) {
        UUID userUuid = user.getUserUuid();
        userService.logout(userUuid);
        return new BaseResponse<>("로그아웃 성공");
    }
}
