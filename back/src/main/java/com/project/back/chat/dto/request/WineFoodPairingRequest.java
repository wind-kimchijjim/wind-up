package com.project.back.chat.dto.request;

import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;

@Getter
@Builder
public class WineFoodPairingRequest {
    private Long id;
    private String name;
    private String type;
    private String region;
    private String grapeVariety;
    private Integer vintage;
    private String description;
    private BigDecimal abv;
    private Integer sweet;
    private Integer fizzy;
    private Integer bold;
    private Integer tannic;
    private Integer acidic;
    private String pairings;
    private String notes;
}