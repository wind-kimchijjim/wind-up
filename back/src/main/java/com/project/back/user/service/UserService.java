package com.project.back.user.service;

import com.project.back.common.domain.User;
import com.project.back.user.dto.UserProfileResponse;

import java.util.UUID;

public interface UserService {
    User upsertGoogleUser(String sub, String email, String name, String picture,
                                 boolean emailVerified, String oauthAccessToken);

    User findByUuid(UUID id);

    User findBySub(String sub);

    void logout(UUID id);

    UserProfileResponse getMyProfile(UUID userUuid);
}
