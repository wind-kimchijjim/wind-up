package com.project.back.auth.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
public class GoogleUserInfo {
    private String id;  // sub
    private String email;
    private String name;
    private String picture;
    @JsonProperty("verified_email")
    private boolean verifiedEmail;
}