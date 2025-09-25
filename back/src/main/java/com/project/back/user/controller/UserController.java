package com.project.back.user.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.user.dto.UserProfileResponse;
import com.project.back.user.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.UUID;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/users")
public class UserController {

    private final UserService userService;

    @GetMapping()
    public BaseResponse<UserProfileResponse> getMyProfile(
            @AuthenticationPrincipal CustomPrincipal user
    ) {
        if (user == null) {
            return new BaseResponse<>(BaseResponseStatus.NO_SIGN_IN);
        }

        UUID userUuid = user.getUserUuid();

        UserProfileResponse body = userService.getMyProfile(userUuid);
        return new BaseResponse<>(body);
    }
}
