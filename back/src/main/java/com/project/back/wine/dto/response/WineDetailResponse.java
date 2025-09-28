package com.project.back.wine.dto.response;

import com.project.back.common.domain.Wine;
import com.project.back.wine.util.Translator;
import com.project.back.wine.util.TextArrayParser;
import lombok.Builder;
import lombok.Getter;

import java.math.BigDecimal;
import java.util.List;

@Getter
@Builder
public class WineDetailResponse {

    private Long id;
    private String name;
    private Integer vintage;
    private String winery;
    private String country;
    private String region;
    private String type;
    private Integer price;
    private String imgUrl;
    private BigDecimal abv;
    private String description;
    private BigDecimal expertRating;

    private Integer sweet;
    private Integer acidic;
    private Integer tannic;
    private Integer bold;
    private Integer fizzy;

    private List<String> notes;
    private List<String> pairings;
    private String grapes;

    private boolean liked;

    public static WineDetailResponse from(Wine w, boolean liked) {

        String description = (w.getDescriptionKo() != null && !w.getDescriptionKo().isBlank()) ? w.getDescriptionKo() : w.getDescription();

        var notesAll    = TextArrayParser.parseNotesWithCounts(w.getNotes());
        var pairingsAll = TextArrayParser.parseSemicolonList(w.getPairings());

        var notesKoTop4 = Translator.toKo(notesAll, Translator.Type.AROMA).stream()
                .distinct()
                .limit(4)
                .toList();

        var pairingsKoTop4 = Translator.toKo(pairingsAll, Translator.Type.PAIRING).stream()
                .distinct()
                .limit(4)
                .toList();

        return WineDetailResponse.builder()
                .id(w.getId())
                .name(w.getName())
                .vintage(w.getVintage())
                .winery(w.getWinery())
                .country(w.getCountry())
                .region(w.getRegion())
                .type(w.getType())
                .price(w.getPrice())
                .imgUrl(w.getImgUrl())
                .abv(w.getAbv())
                .description(description)
                .expertRating(w.getExpertRating())
                .sweet(w.getSweet())
                .acidic(w.getAcidic())
                .tannic(w.getTannic())
                .bold(w.getBold())
                .fizzy(w.getFizzy())
                .notes(notesKoTop4)
                .pairings(pairingsKoTop4)
                .grapes(w.getGrapes())
                .liked(liked)
                .build();
    }
}
