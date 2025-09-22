package com.project.back.user.dto;


import java.time.LocalDate;

public record AdditionalUserInfoDto(
        Boolean gender,
        LocalDate birthday
) {}
