package com.project.back.wine.util;

import java.util.Arrays;
import java.util.List;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

public class TextArrayParser {
    private static final Pattern TRAILING_COUNT = Pattern.compile("\\s*\\(\\d+\\)\\s*$"); // 예: "citrus(4503)" → "citrus"

    private TextArrayParser() {}

    public static List<String> parseNotesWithCounts(String s) {
        if (s == null) return List.of();
        return Arrays.stream(s.split(";"))
                .map(String::trim)
                .filter(str -> !str.isEmpty())
                .map(str -> TRAILING_COUNT.matcher(str).replaceAll(""))
                .collect(Collectors.toList());
    }

    public static List<String> parseSemicolonList(String s) {
        if (s == null) return List.of();
        return Arrays.stream(s.split(";"))
                .map(String::trim)
                .filter(str -> !str.isEmpty())
                .collect(Collectors.toList());
    }
}
