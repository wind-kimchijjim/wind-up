package com.project.back.wine.service;

import com.project.back.wine.dto.response.ReviewResponse;

import java.util.List;
import java.util.UUID;

public interface WineReviewService {
    List<ReviewResponse> getList(Long wineId, int page, int size , String sortKey, UUID userUuid);

    List<ReviewResponse> getMyReviews(UUID userUuid);
}
