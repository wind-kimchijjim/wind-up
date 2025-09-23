package com.project.back.wine.util;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

public class Translator {

    public enum Type { AROMA, PAIRING }

    private static final Map<String, String> AROMA_EN_KO = Map.ofEntries(
            Map.entry("ageing", "숙성 향"),
            Map.entry("black fruit", "검은 과일 향"),
            Map.entry("citrus", "시트러스"),
            Map.entry("dried fruit", "말린 과일 향"),
            Map.entry("earthy", "흙 향"),
            Map.entry("floral", "꽃향기"),
            Map.entry("oaky", "오크 향"),
            Map.entry("red fruit", "붉은 과일향"),
            Map.entry("spices", "스파이스"),
            Map.entry("tree fruit", "나무 열매 향"),
            Map.entry("tropical", "열대 과일 향"),
            Map.entry("vegetal", "채소향"),
            Map.entry("yeasty", "발효 향")
    );

    private static final Map<String, String> PAIRING_EN_KO = Map.ofEntries(
            Map.entry("any junk food will do", "정크푸드"),
            Map.entry("aperitif", "식전주"),
            Map.entry("appetizers and snacks", "전채 및 스낵"),
            Map.entry("beef", "소고기"),
            Map.entry("blue cheese", "블루 치즈"),
            Map.entry("cured meat", "훈제육"),
            Map.entry("fruity desserts", "과일 디저트"),
            Map.entry("game (deer, venison)", "사슴"),
            Map.entry("goat's milk cheese", "산양유 치즈"),
            Map.entry("goat’s milk cheese", "산양유 치즈"), // 스마트 따옴표 대응
            Map.entry("lamb", "양고기"),
            Map.entry("lean fish", "저지방 생선"),
            Map.entry("mature and hard cheese", "하드 치즈"),
            Map.entry("mild and soft cheese", "부드러운 치즈"),
            Map.entry("mushrooms", "버섯"),
            Map.entry("pasta", "파스타"),
            Map.entry("pork", "돼지고기"),
            Map.entry("poultry", "가금류"),
            Map.entry("rich fish (salmon, tuna etc)", "기름진 생선"),
            Map.entry("shellfish", "갑각류"),
            Map.entry("spicy food", "매운 음식"),
            Map.entry("sweet desserts", "달콤한 디저트"),
            Map.entry("veal", "송아지 고기"),
            Map.entry("vegetarian", "채식 요리")
    );

    private Translator() {
    }

    // 단일 변환
    public static String toKo(String text, Type type) {
        if (text == null) return null;
        String key = normalize(text);
        return dict(type).getOrDefault(key, text);
    }

    // 리스트 변환
    public static List<String> toKo(List<String> texts, Type type) {
        if (texts == null) return List.of();
        return texts.stream()
                .map(s -> toKo(s, type))
                .collect(Collectors.toList());
    }

    private static Map<String, String> dict(Type type) {
        return (type == Type.AROMA) ? AROMA_EN_KO : PAIRING_EN_KO;
    }

    // 정규화
    private static String normalize(String s) {
        String t = s.toLowerCase().trim()
                .replace('’', '\'')  // 스마트 따옴표 → ASCII
                .replace('-', ' ')
                .replace('&', ' ');
        return t.replaceAll("\\s+", " ");
    }
}
