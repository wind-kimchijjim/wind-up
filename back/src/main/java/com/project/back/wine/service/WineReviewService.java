package com.project.back.wine.service;

import com.project.back.wine.dto.request.ReviewCreateRequest;
import com.project.back.wine.dto.response.MyReviewListItemResponse;
import com.project.back.wine.dto.response.WineDetailReviewItemResponse;

import java.util.List;
import java.util.UUID;

public interface WineReviewService {
    List<WineDetailReviewItemResponse> getList(Long wineId, int page, int size , String sortKey, UUID userUuid);

    List<MyReviewListItemResponse> getMyReviews(UUID userUuid);

    WineDetailReviewItemResponse create(UUID userUuid, Long wineId, ReviewCreateRequest request);
}
