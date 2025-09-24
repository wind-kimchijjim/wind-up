package com.project.back.wine.controller;

import com.project.back.auth.principal.CustomPrincipal;
import com.project.back.common.domain.WineLike;
import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.wine.service.WineLikeService;
import com.project.back.wine.service.WineService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.UUID;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/wines")
public class WineLikeController {

    private final WineLikeService wineLikeService;

    @PostMapping("/{wineId}/likes")
    public BaseResponse<Map<String, Object>> like(
            @AuthenticationPrincipal CustomPrincipal user,
            @PathVariable Long wineId
    ) {
        if (user == null) {
            return new BaseResponse<>(BaseResponseStatus.NO_SIGN_IN);
        }

        UUID userUuid = user.getUserUuid();

        Map<String, Object> responseData = Map.of(
                "wines", wineLikeService.like(wineId, userUuid)
        );

        return new BaseResponse<>(responseData);
    }

    @DeleteMapping("/{wineId}/likes")
    public BaseResponse<Map<String, Object>> unlike(@PathVariable Long wineId) {
        UUID userUuid = SecurityUtils.currentUserUuid();
        return new BaseResponse<>(wineLikeService.unlike(wineId, userUuid));
    }
}
