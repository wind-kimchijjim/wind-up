package com.project.back.auth.principal;

import com.project.back.common.enums.UserRole;
import lombok.Getter;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.core.oidc.OidcIdToken;
import org.springframework.security.oauth2.core.oidc.OidcUserInfo;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;

import java.util.*;

@Getter
public class CustomPrincipal implements OidcUser {
    private final UUID userUuid;
    private final String email;
    private final UserRole role;
    private final String name;

    private final OidcUser delegate;
    /** OIDC 로그인 경로용 (delegate 존재) */
    public CustomPrincipal(OidcUser delegate, UUID userUuid, UserRole role, String email, String nickname) {
        this.delegate = delegate;
        this.userUuid = userUuid;
        this.role = role;
        this.email = email;
        this.name = nickname;
    }

    /** JWT 인증 경로용 (delegate 없음) */
    public CustomPrincipal(UUID userUuid, String email, UserRole role, String nickname) {
        this.delegate = null;
        this.userUuid = userUuid;
        this.role = role;
        this.email = email;
        this.name = nickname;
    }
    @Override public String getName() {
        if (delegate != null) return delegate.getName();
        return email != null ? email : String.valueOf(userUuid);
    }
    @Override public Map<String, Object> getClaims() { return delegate != null ? delegate.getClaims() : Map.of(); }
    @Override public OidcUserInfo getUserInfo() { return delegate != null ? delegate.getUserInfo() : null; }
    @Override public OidcIdToken getIdToken() { return delegate != null ? delegate.getIdToken() : null; }
    @Override public Map<String, Object> getAttributes() { return delegate != null ? delegate.getAttributes() : Map.of(); }
    @Override public Collection<? extends GrantedAuthority> getAuthorities() {
        if (delegate != null) return delegate.getAuthorities();
        String roleName = role != null ? role.name() : "USER";
        if (!roleName.startsWith("ROLE_")) roleName = "ROLE_" + roleName;
        return List.of(new SimpleGrantedAuthority(roleName));
    }

    // 편의 메서드
    public String getEmail() {
        if (delegate != null) {
            Object v = delegate.getAttributes().get("email");
            if (v instanceof String s) return s;
        }
        return email;
    }
}
