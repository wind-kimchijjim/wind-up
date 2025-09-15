package com.project.back.auth.oauth.service;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.domain.User;
import com.project.back.user.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserRequest;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserService;
import org.springframework.security.oauth2.client.userinfo.OAuth2UserService;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class GoogleOAuth2UserService implements OAuth2UserService<OidcUserRequest, OidcUser> {
    private final UserService userService;
    @Override
    public OidcUser loadUser(OidcUserRequest userRequest) throws OAuth2AuthenticationException {
        // 기본 사용자 정보
        OidcUserService delegate = new OidcUserService();
        OidcUser oidcUser = delegate.loadUser(userRequest);

        // OAuth AcecssToken 추출
        String oauthAccessToken = userRequest.getAccessToken().getTokenValue();

        // 사용자 정보 추출
        String sub = oidcUser.getAttribute("sub");
        String email = oidcUser.getAttribute("email");
        // TODO: 실제 이름 -> 나중에 닉네임 생성으로 바꾸기
        String name = oidcUser.getAttribute("name");
        String picture = oidcUser.getAttribute("picture");
        boolean emailVerified = false;
        Boolean ev = oidcUser.getEmailVerified();
        if (ev != null) emailVerified = ev;

//        String oauthAccessToken = userRequest.getAccessToken().getTokenValue();
        // user upsert
        User user = userService.upsertGoogleUser(
                sub, email, name, picture, emailVerified, oauthAccessToken
        );

        // 5. JWT 생성용 CustomPrincipal 반환
        return new CustomPrincipal(oidcUser, user.getUuid(), user.getRole(), user.getEmail(), user.getNickname());
    }
}
