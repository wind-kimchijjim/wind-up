package com.project.back.user.service;

import com.project.back.auth.dto.PeopleResponseDto;
import com.project.back.auth.oauth.client.GooglePeopleApiClient;
import com.project.back.auth.repository.RefreshTokenRepository;
import com.project.back.common.domain.User;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.enums.Provider;
import com.project.back.common.enums.UserRole;
import com.project.back.common.exception.BaseException;
import com.project.back.user.dto.AdditionalUserInfoDto;
import com.project.back.user.dto.UserProfileResponse;
import com.project.back.user.repository.UserRepository;
import com.project.back.wine.dto.response.WineItemResponse;
import com.project.back.wine.repository.WineLikeRepository;
import com.project.back.wine.repository.WineRepository;
import com.project.back.wine.repository.WineReviewRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.UUID;

@Slf4j
@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {

    private final UserRepository userRepository;
    private final WineRepository wineRepository;
    private final WineLikeRepository wineLikeRepository;
    private final WineReviewRepository wineReviewRepository;
    private final RefreshTokenRepository refreshTokenRepository;
    private final GooglePeopleApiClient googlePeopleApiClient;

    @Override
    public User upsertGoogleUser(String sub, String email, String name, String picture,
                                 boolean emailVerified, String oauthAccessToken) {
        return userRepository.findByProviderSub(sub)
                .map(user -> updateExistingUser(user, email, name, picture, emailVerified))
                .orElseGet(() -> createNewGoogleUser(sub, email, name, picture, emailVerified, oauthAccessToken));
    }

    @Override
    public User findByUuid(UUID id) {
        return userRepository.findById(id).orElseThrow(() -> {
            throw new BaseException(BaseResponseStatus.DISABLED_USER);
        });
    }

    @Override
    public User findBySub(String sub) {
        return userRepository.findByProviderSub(sub).orElseThrow(() -> {
            throw new BaseException(BaseResponseStatus.DISABLED_USER);
        });
    }

    @Override
    public void logout(UUID userUuid) {
        refreshTokenRepository.deleteByUserUuid(userUuid);
        log.info("Logout completed for user: {}", userUuid);
    }

    @Override
    public UserProfileResponse getMyProfile(UUID userUuid) {
        User user = userRepository.findByUuid(userUuid)
                .orElseThrow(() -> new IllegalArgumentException("존재하지 않는 사용자입니다: " + userUuid));

        long likeCount = wineLikeRepository.countByUserUuid(userUuid);
        long reviewCount = wineReviewRepository.countByUserUuid(userUuid);

        var recent5 = wineLikeRepository.findRecentLikedWines(userUuid, PageRequest.of(0, 5));

        var recentDtos = recent5.stream()
                .map(v -> WineItemResponse.builder()
                        .id(v.getId())
                        .name(v.getName())
                        .vintage(v.getVintage())
                        .type(v.getType())
                        .price(v.getPrice())
                        .imgUrl(v.getImgUrl())
                        .expertRating(v.getExpertRating())
                        .build())
                .toList();

        return UserProfileResponse.builder()
                .uuid(user.getUuid())
                .nickname(user.getNickname())
                .email(user.getEmail())
                .likeCount(likeCount)
                .reviewCount(reviewCount)
                .recentLikedWines(recentDtos)
                .build();
    }

    private User updateExistingUser(User user, String email, String name, String picture, boolean emailVerified) {
        // 내부 관리값(닉네임 등) 정책에 따라 갱신 여부 결정
        user.setEmail(email);
        user.setNickname(name);            // 우리 서비스에서 별도 닉네임 운용한다면 이 줄은 제거 고려
        user.setProfileImgUrl(picture);
        user.setEmailVerified(emailVerified);
        return userRepository.save(user);  // @Transactional이면 dirty checking으로도 OK
    }

    private User createNewGoogleUser(String sub, String email, String name, String picture,
                                     boolean emailVerified, String accessToken) {

        AdditionalUserInfoDto additionalInfo = fetchAdditionalUserInfo(accessToken);

        User newUser = User.builder()
                .providerSub(sub)
                .email(email)
                .nickname(name) // 초기 닉네임은 구글 이름으로
                .profileImgUrl(picture)
                .emailVerified(emailVerified)
                .gender(additionalInfo.gender())     // Boolean: true=남성, false=여성, null=미설정
                .birthday(additionalInfo.birthday()) // LocalDate or null
                .provider(Provider.GOOGLE)
                .role(UserRole.USER)
                .build();

        return userRepository.save(newUser);
    }

    private AdditionalUserInfoDto fetchAdditionalUserInfo(String oauthAccessToken) {
        try {
            PeopleResponseDto pr = googlePeopleApiClient.fetchMe(oauthAccessToken);
            if (pr == null) {
                return new AdditionalUserInfoDto(null, null);
            }
            Boolean gender = extractGender(pr);
            LocalDate birthday = extractBirthday(pr);
            return new AdditionalUserInfoDto(gender, birthday);
        } catch (Exception e) {
            log.warn("Failed to fetch additional user info from Google People API", e);
            return new AdditionalUserInfoDto(null, null);
        }
    }

    private Boolean extractGender(PeopleResponseDto pr) {
        if (pr.getGenders() != null && !pr.getGenders().isEmpty()) {
            String v = pr.getGenders().get(0).getValue();
            if (v == null) return null;
            return switch (v.toLowerCase()) {
                case "male" -> Boolean.TRUE;   // 남자 → true
                case "female" -> Boolean.FALSE; // 여자 → false
                default -> null;                // unspecified 등 → null
            };
        }
        return null;
    }

    private LocalDate extractBirthday(PeopleResponseDto pr) {
        if (pr.getBirthdays() != null && !pr.getBirthdays().isEmpty()) {
            PeopleResponseDto.Birthday.DatePart d = pr.getBirthdays().get(0).getDate();
            if (d != null && d.getYear() != null && d.getMonth() != null && d.getDay() != null) {
                return LocalDate.of(d.getYear(), d.getMonth(), d.getDay());
            }
        }
        return null;
    }
}
