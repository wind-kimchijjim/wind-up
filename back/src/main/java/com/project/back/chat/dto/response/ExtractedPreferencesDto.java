package com.project.back.chat.dto.response;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ExtractedPreferencesDto {
    private String type;
    private Double price;
    private Double abv;
    private Integer rating;
    private Integer lightBold;
    private Integer drySweet;
    private Integer softAcidic;
    private Integer smoothTannic;
    private Integer gentleFizzy;
}
