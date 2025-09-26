package com.project.back.wine.service;

import com.project.back.wine.dto.request.ReviewWriteRequest;
import com.project.back.wine.dto.response.MyReviewListItemResponse;
import com.project.back.wine.dto.response.WineDetailReviewItemResponse;

import java.util.List;
import java.util.UUID;

public interface WineReviewService {
    List<WineDetailReviewItemResponse> getList(Long wineId, int page, int size , String sortKey, UUID userUuid);

    List<MyReviewListItemResponse> getMyReviews(UUID userUuid);

    WineDetailReviewItemResponse create(UUID userUuid, Long wineId, ReviewWriteRequest request);

    WineDetailReviewItemResponse update(UUID userUuid, Long reviewId, ReviewWriteRequest request);

    void delete(UUID userUuid, Long reviewId);

    List<WineDetailReviewItemResponse> getAllReviews(Long wineId, String sort, UUID userUuid);
}
