package com.project.back.auth.oauth.client;

import com.project.back.auth.dto.PeopleResponseDto;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;

@Component
@RequiredArgsConstructor
@Slf4j
public class GooglePeopleApiClient {

    private final WebClient webClient;

    public PeopleResponseDto fetchMe(String oauthAccessToken) {
        try {
            return webClient.get()
                    .uri("https://people.googleapis.com/v1/people/me", uriBuilder -> uriBuilder
                            .queryParam("personFields", "genders,birthdays")
                            .build())
                    .headers(headers -> headers.setBearerAuth(oauthAccessToken))
                    .retrieve()
                    .bodyToMono(PeopleResponseDto.class)
                    .block();
        } catch (Exception e) {
            log.warn("Failed to fetch additional user info from Google People API", e);
            return null;  // 실패 시 null 반환하여 기본 정보로만 진행
        }
    }
}
