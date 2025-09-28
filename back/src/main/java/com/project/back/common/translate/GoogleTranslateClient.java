package com.project.back.common.translate;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Component
public class GoogleTranslateClient {

    private final RestClient http = RestClient.create();
    @Value("${google.translate.api.key}")
    private String apiKey;
    @Value("${google.translate.api.url}")
    private String apiUrl;

    public String translateTo(String text, String targetLang, String sourceLang) {
        if (text == null || text.isBlank()) return text;

        String url = apiUrl + "?key=" + apiKey;

        MultiValueMap<String, String> body = new LinkedMultiValueMap<>();
        body.add("q", text);
        body.add("target", targetLang);
        if (sourceLang != null && !sourceLang.isBlank()) {
            body.add("source", sourceLang);
        }
        body.add("format", "text");

        try {
            TranslationResponse res = http.post()
                    .uri(url)
                    .contentType(MediaType.APPLICATION_FORM_URLENCODED)
                    .accept(MediaType.APPLICATION_JSON)
                    .body(body)
                    .retrieve()
                    .body(TranslationResponse.class);

            if (res == null || res.data == null || res.data.translations == null || res.data.translations.isEmpty()) {
                return null;
            }
            String translated = res.data.translations.get(0).translatedText;
            return (translated != null && !translated.isBlank()) ? translated : null;

        } catch (RestClientException e) {
            return null;
        }
    }

    // ===== 응답 DTO =====
    public static class TranslationResponse {
        public Data data;
    }

    public static class Data {
        public java.util.List<Translation> translations;
    }

    public static class Translation {
        public String translatedText;
    }
}
