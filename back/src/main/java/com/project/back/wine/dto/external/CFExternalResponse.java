package com.project.back.wine.dto.external;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.util.List;

@Getter
public class CFExternalResponse {

    @JsonProperty("request_id")
    private String requestId;

    @JsonProperty("pool_size")
    private Integer poolSize;

    private List<Item> items;

    @JsonProperty("needs_likes")
    private Boolean needsLikes;

    private String message;

    @Getter
    @Setter
    public static class Item {
        @JsonProperty("wine_id")
        private Long wineId;
        private Scores scores;
        private Summary summary;
    }

    @Getter
    @Setter
    public static class Scores {
        @JsonProperty("final_score")
        private Double finalScore;
        @JsonProperty("text_sim")
        private Double textSim;
        @JsonProperty("taste_sim")
        private Double tasteSim;
    }

    @Getter
    @Setter
    public static class Summary {
        @JsonProperty("wine_id")
        private Long wineId;
        private String name;
        private String type;
        private Integer price;
        @JsonProperty("expert_rating")
        private BigDecimal expertRating;
        private Integer vintage;
        @JsonProperty("img_url")
        private String imgUrl;
    }
}
