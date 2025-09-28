package com.project.back.chat.dto.response;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
@JsonIgnoreProperties(ignoreUnknown = true)
public class ExtractedPreferencesDto {
    private String type;
    private Double price;
    private Double abv;
    private Integer rating;
    private Integer bold;
    private Integer sweet;
    private Integer acidic;
    private Integer tannic;
    private Integer fizzy;
}
