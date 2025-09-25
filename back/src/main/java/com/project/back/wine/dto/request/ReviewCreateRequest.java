package com.project.back.wine.dto.request;

import jakarta.validation.constraints.*;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
public class ReviewCreateRequest {

    @NotBlank
    private String content;

    @NotNull
    @DecimalMin(value = "1.0")
    @DecimalMax(value = "5.0")
    private BigDecimal rating;
}
