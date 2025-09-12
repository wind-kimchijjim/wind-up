package com.project.back.auth.principal;

import com.project.back.common.enums.UserRole;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.core.user.OAuth2User;

import java.util.*;

@Getter
@RequiredArgsConstructor
public class CustomPrincipal implements OAuth2User {
    private final UUID userId;
    private final String email;
    private final UserRole role;
    private final String name;

    @Override
    public Map<String, Object> getAttributes() {
        return Collections.emptyMap();
    }

    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        return List.of(new SimpleGrantedAuthority("ROLE_" + role.name()));
    }

    public boolean isAdmin() {
        return UserRole.ADMIN.equals(role);
    }

    public boolean isUser() {
        return UserRole.USER.equals(role);
    }

    public boolean hasRole(UserRole targetRole) {
        return targetRole.equals(role);
    }

    @Override
    public String toString() {
        return "CustomPrincipal{" +
                "userId=" + userId +
                ", email='" + email + '\'' +
                ", role=" + role +
                ", name='" + name + '\'' +
                '}';
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        CustomPrincipal that = (CustomPrincipal) o;
        return Objects.equals(userId, that.userId);
    }

    @Override
    public int hashCode() {
        return Objects.hash(userId);
    }
}
