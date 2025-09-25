package com.project.back.wine.dto.external;

import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.util.List;

@Getter
@Setter
public class SimilarExternalResponse {
    private Long baseWineId;
    private List<Neighbor> neighbors;

    @Getter
    @Setter
    public static class Neighbor {
        private Long neighborWineId;
        private Double finalScore;
        private Double textSim;
        private Double tasteSim;
        private Summary summary;
    }

    @Getter
    @Setter
    public static class Summary {
        private Long wineId;
        private String name;
        private String type;
        private Integer price;
        private BigDecimal expertRating;
        private Integer vintage;
        private String imgUrl;
    }
}
