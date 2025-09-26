package com.project.back.wine.service;

import com.project.back.common.domain.User;
import com.project.back.common.domain.Wine;
import com.project.back.common.domain.WineReview;
import com.project.back.user.repository.UserRepository;
import com.project.back.wine.dto.request.ReviewWriteRequest;
import com.project.back.wine.dto.response.MyReviewListItemResponse;
import com.project.back.wine.dto.response.WineDetailReviewItemResponse;
import com.project.back.wine.repository.WineRepository;
import com.project.back.wine.repository.WineReviewRepository;
import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class WineReviewServiceImpl implements WineReviewService {

    private final WineRepository wineRepository;
    private final WineReviewRepository wineReviewRepository;
    private final UserRepository userRepository;

    @Override
    public List<WineDetailReviewItemResponse> getList(Long wineId, int page, int size, String sortKey, UUID userUuid) {

        // 정렬 키 매핑
        Sort sortOption = switch (sortKey) {
            case "recentDesc" -> Sort.by("createdAt").descending();
            case "ratingDesc" -> Sort.by("rating").descending();
            case "ratingAsc" -> Sort.by("rating").ascending();
            default -> throw new IllegalArgumentException("허용되지 않은 정렬 키입니다: " + sortKey);
        };

        // 페이징 + 정렬 적용해서 조회
        Page<WineReview> reviewPage = wineReviewRepository.findByWineId(
                wineId, PageRequest.of(page, size, sortOption));

        List<WineReview> reviews = reviewPage.getContent();

        // 리뷰에서 필요한 userUuid 모으기
        Set<UUID> uuids = reviews.stream()
                .map(WineReview::getUserUuid)
                .filter(Objects::nonNull)
                .collect(Collectors.toSet());

        // 배치 조회 후 Map으로 변환
        Map<UUID, User> userMap = userRepository.findAllByUuidIn(uuids).stream()
                .collect(Collectors.toMap(User::getUuid, Function.identity()));

        // 와인명
        var wine = wineRepository.findById(wineId)
                .orElseThrow(() -> new IllegalArgumentException("존재하지 않는 와인입니다: " + wineId));

        // DTO 변환
        return reviews.stream()
                .map(r -> {
                    boolean isMine = userUuid != null && userUuid.equals(r.getUserUuid());

                    String author = Optional.ofNullable(userMap.get(r.getUserUuid()))
                            .map(User::getNickname)
                            .orElse("알 수 없음");

                    return WineDetailReviewItemResponse.from(r, author, isMine);
                })
                .toList();
    }

    @Override
    public List<MyReviewListItemResponse> getMyReviews(UUID userUuid) {
        List<WineReview> reviews = wineReviewRepository.findByUserUuid(userUuid);

        return reviews.stream()
                .map(r -> {
                    String wineName = wineRepository.findById(r.getWineId())
                            .map(Wine::getName)
                            .orElse("알 수 없음");

                    return MyReviewListItemResponse.from(r, wineName);
                })
                .toList();
    }

    @Override
    @Transactional
    public WineDetailReviewItemResponse create(UUID userUuid, Long wineId, ReviewWriteRequest request) {
        if (userUuid == null) {
            throw new IllegalArgumentException("로그인이 필요합니다.");
        }

        User user = userRepository.findByUuid(userUuid)
                .orElseThrow(() -> new IllegalArgumentException("존재하지 않는 사용자입니다. userUuid=" + userUuid));

        if (wineReviewRepository.existsByUserUuidAndWineId(userUuid, wineId)) {
            throw new IllegalStateException("이미 이 와인에 대한 리뷰를 작성하셨습니다.");
        }

        WineReview review  = new WineReview();
        review.setWineId(wineId);
        review.setUserUuid(userUuid);
        review.setRating(request.getRating());
        review.setContent(request.getContent());

        WineReview saved = wineReviewRepository.save(review);

        return WineDetailReviewItemResponse.from(saved, user.getNickname(), true);
    }

    @Override
    @Transactional
    public WineDetailReviewItemResponse update(UUID userUuid, Long reviewId, ReviewWriteRequest request) {
        if (userUuid == null) throw new IllegalArgumentException("로그인이 필요합니다.");

        WineReview review = wineReviewRepository.findById(reviewId)
                .orElseThrow(() -> new IllegalArgumentException("리뷰를 찾을 수 없습니다. id=" + reviewId));

        User user = userRepository.findByUuid(userUuid)
                .orElseThrow(() -> new IllegalArgumentException("존재하지 않는 사용자입니다. userUuid=" + userUuid));

        if (!review.getUserUuid().equals(userUuid)) {
            throw new IllegalStateException("본인이 작성한 리뷰만 수정할 수 있습니다.");
        }

        if (request.getRating() != null) {
            review.setRating(request.getRating());
        }
        if (request.getContent() != null) {
            String trimmed = request.getContent().trim();
            if (trimmed.isEmpty()) {
                throw new IllegalArgumentException("내용은 비어 있을 수 없습니다.");
            }
            review.setContent(trimmed);
        }

        return WineDetailReviewItemResponse.from(review, user.getNickname(), true);
    }

    @Override
    public void delete(UUID userUuid, Long reviewId) {
        if (userUuid == null) throw new IllegalArgumentException("로그인이 필요합니다.");

        var review = wineReviewRepository.findById(reviewId)
                .orElseThrow(() -> new IllegalArgumentException("리뷰를 찾을 수 없습니다. id=" + reviewId));

        if (!review.getUserUuid().equals(userUuid)) {
            throw new IllegalStateException("본인이 작성한 리뷰만 삭제할 수 있습니다.");
        }

        wineReviewRepository.delete(review);
    }

    @Override
    public List<WineDetailReviewItemResponse> getAllReviews(Long wineId, String sort, UUID userUuid) {
        List<Object[]> rows = wineReviewRepository.findReviewsWithNickname(wineId);

        List<WineDetailReviewItemResponse> result = rows.stream()
                .map(row -> {
                    WineReview review = (WineReview) row[0];
                    String nickname = (String) row[1];
                    boolean isMine = review.getUserUuid().equals(userUuid);

                    return WineDetailReviewItemResponse.from(review, nickname, isMine);
                })
                .toList();

        return switch (sort) {
            case "ratingDesc" -> result.stream()
                    .sorted(Comparator.comparing(WineDetailReviewItemResponse::getRating).reversed())
                    .toList();
            case "ratingAsc" -> result.stream()
                    .sorted(Comparator.comparing(WineDetailReviewItemResponse::getRating))
                    .toList();
            default -> result.stream()
                    .sorted(Comparator.comparing(WineDetailReviewItemResponse::getCreatedAt).reversed())
                    .toList();
        };
    }
}
