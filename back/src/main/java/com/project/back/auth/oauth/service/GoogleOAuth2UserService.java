package com.project.back.auth.oauth.service;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.domain.User;
import com.project.back.user.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.oauth2.client.userinfo.DefaultOAuth2UserService;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserRequest;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class GoogleOAuth2UserService extends DefaultOAuth2UserService {
    private final UserService userService;
    @Override
    public OAuth2User loadUser(OAuth2UserRequest userRequest) throws OAuth2AuthenticationException {
        // 기본 사용자 정보
        OAuth2User oauth2User  = super.loadUser(userRequest);

        // OAuth AcecssToken 추출
        String oauthAccessToken = userRequest.getAccessToken().getTokenValue();

        // 사용자 정보 추출
        String sub = oauth2User.getAttribute("sub");
        String email = oauth2User.getAttribute("email");
        // TODO: 실제 이름 -> 나중에 닉네임 생성으로 바꾸기
        String name = oauth2User.getAttribute("name");
        String picture = oauth2User.getAttribute("picture");
        Boolean emailVerified = oauth2User.getAttribute("email_verified");

        // user upsert
        User user = userService.upsertGoogleUser(
                sub, email, name, picture,
                emailVerified != null ? emailVerified : false,
                oauthAccessToken
        );

        // 5. JWT 생성용 CustomPrincipal 반환
        return new CustomPrincipal(user.getUuid(), email, user.getRole(), user.getNickname());
    }
}
