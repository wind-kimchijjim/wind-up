package com.project.back.wine.dto.external;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Builder;
import lombok.Getter;

import java.util.List;

@Getter
@Builder
public class CFExternalRequest {
    @JsonProperty("liked_wine_ids")
    private List<Long> likedWineIds;

    @JsonProperty("use_mmr")
    private boolean useMmr;

    @JsonProperty("enforce_same_type")
    private boolean enforceSameType;
}
