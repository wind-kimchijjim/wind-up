package com.project.back.auth.dto;

import lombok.Data;

import java.util.List;

/**
 * Google People API 응답 DTO (필요한 필드만)
 * GET https://people.googleapis.com/v1/people/me?personFields=genders,birthdays
 */
@Data
public class PeopleResponseDto {
    private List<Gender> genders;
    private List<Birthday> birthdays;

    @Data
    public static class Gender {
        // 예: "male", "female", "unspecified"
        private String value;
        // 필요하면 추가 필드(예: formattedValue, metadata 등) 확장 가능
    }

    @Data
    public static class Birthday {
        private DatePart date; // 일부만 올 수 있음 (year=null 등)

        @Data
        public static class DatePart {
            private Integer year;   // nullable
            private Integer month;  // 1~12 or null
            private Integer day;    // 1~31 or null
        }
    }
}
