package com.project.back.common.translate;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class TranslationServiceImpl implements TranslationService {

    private final GoogleTranslateClient client;

    @Value("${google.translate.target:ko}")
    private String target;

    @Override
    public String toKorean(String englishText) {
        return client.translateTo(englishText, target, "en");
    }
}
