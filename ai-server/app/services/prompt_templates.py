from typing import Dict, List

class PromptTemplates:
    """LLM 프롬프트 템플릿 관리 클래스"""
    
    @staticmethod
    def get_intent_classification_prompt(message: str, context_str: str) -> str:
        """의도 분류 프롬프트"""
        return f"""
            이 서비스는 사용자에게 와인을 추천해주는 서비스입니다.
다음 대화 맥락과 사용자 메시지를 보고 사용자의 의도를 정확히 분류해주세요.

대화 맥락:
{context_str}

현재 사용자 메시지: "{message}"

의도 분류 기준:
1. wine_recommendation: 와인 추천 요청
   - 명시적 와인 요청:
     - "와인 추천해줘", "레드와인 찾아줘", "스파클링 와인 뭐가 좋아?", "프랑스 와인 중에 괜찮은 거 있어?"
   - 상황/활동 언급:
     - "해변에서 마실거", "데이트할 때", "캠핑할 때 마실 와인", "바베큐 파티에서", "결혼기념일", "크리스마스", "혼술할 때"
   - 분위기/감정 표현:
     - "기분 좋을 때", "우울할 때", "스트레스 받을 때", "축하하는 자리", "낭만적인 분위기", "시원한 느낌", "분위기 내고 싶을 때"
   - 음식/장소 언급:
     - "스테이크랑", "치즈랑", "스시랑", "해산물이랑", "집에서", "레스토랑에서"
   - 가격대/특성 언급:
     - "3만원대", "5만원대", "저렴한 와인", "달달한 와인", "도수 낮은 와인", "깔끔한 맛", "부드러운 와인", "탄닌이 강하지 않은 와인"
   - 불완전/암시적 표현:
     - "뭔가 시원한거", "어울리는거", "달달한 느낌", "가볍게 마실만한거", "고급스러운거 하나", "분위기 낼 수 있는거"

   → 핵심: **맥락상 와인이 연상될 수 있는 표현이 있으면 반드시 wine_recommendation으로 분류**

2. general_to_wine: 와인과 무관한 일상 대화
   - 순수한 일상 대화:
     - "오늘 날씨 좋네", "안녕하세요", "몇 시야?"
   - 와인 서비스와 관련 없는 질문:
     - "커피 추천해줘", "맥주 뭐가 좋아?", "스포츠 결과 알려줘"

판단 원칙:
- 사용자가 "~어울리는거", "~마실거", "~할 때" 등의 표현을 하면 **wine_recommendation**으로 분류
- 맥락상 음식, 장소, 기분, 상황이 와인과 연결될 수 있으면 **wine_recommendation**
- 와인과 완전히 무관할 때만 **general_to_wine**
- 의심스러우면 항상 **wine_recommendation**으로 분류

출력 형식:
반드시 JSON으로만 응답
예시) {{"intent": "wine_recommendation"}}

        """
        # return f"""
        #     다음 대화 맥락과 사용자 메시지를 보고 사용자의 의도를 정확히 분류해주세요.

        #     대화 맥락:
        #     {context_str}

        #     현재 사용자 메시지: "{message}"

        #     의도 분류 옵션:
        #     1. wine_recommendation: 와인 추천 요청 (예: "해변에서 마실 와인 추천해줘", "3만원대 레드와인 찾아줘")
        #     2. food_to_wine: 음식을 기반으로 와인 추천 요청 (예: "스테이크 먹을 건데 어떤 와인?", "파스타와 어울리는 와인")
        #     3. wine_to_food: 와인을 기반으로 음식 추천 요청 (예: "이 와인이랑 어울리는 음식은?", "샤르도네랑 먹을 음식")
        #     4. wine_knowledge: 와인 지식 질문 (예: "피노 그리지오가 뭐야?", "타닌이 뭔가요?")
        #     5. general_to_wine: 일반 대화이지만 와인으로 연결 가능 (예: "오늘 날씨 좋네", "친구 만나러 가")

        #     JSON 형식으로만 응답해주세요:
        #     {{"intent": "분류결과"}}
        # """
    

    @staticmethod
    def get_wine_recommendation_prompt(message: str, context_str: str) -> str:
        """와인 추천 프롬프트"""
        return f"""
            사용자가 와인 추천을 요청했습니다. 다음 정보를 추출해주세요.

            대화 맥락:
            {context_str}

            현재 요청: "{message}"

            사용자의 요청과 잘 어울리는 와인 특성을 추출해주세요. 다음 JSON 형식으로 와인 특성을 추출해주세요:
            {{
            "extracted_preferences": {{
                "type": "White|Red|Sparkling|Rosé|Dessert|Fortified",
                "price": 가격(원),
                "abv": 알코올도수,
                "rating": 평점(1-5),
                "bold": 0-100(100에 가까울수록 무거움),
                "sweet": 0-100(100에 가까울수록 달달함),
                "acidic": 0-100(100에 가까울수록 산도 높음),
                "tannic": 0-100(100에 가까울수록 탄닌 높음),
                "fizzy": 0-100(100에 가까울수록 탄산 강함)
            }},
            "ai_response": "자연스러운 대화 응답 (왜 이런 특성을 가진 와인을 추천하는지 이유를 너무 길지않게 설명해주세요)"
            }}

            언급되지 않은 특성은 와인 타입에 맞는 일반적인 값을 사용하세요.
        """
    # 가격은 원화를 달러로 변환하고, 언급되지 않은 특성은 와인 타입에 맞는 일반적인 값을 사용하세요.

    @staticmethod
    def get_food_to_wine_prompt(message: str, context_str: str) -> str:
        """음식 기반 와인 추천 프롬프트"""
        return f"""
            사용자가 특정 음식에 어울리는 와인을 요청했습니다.

            대화 맥락:
            {context_str}

            현재 요청: "{message}"

            음식을 분석하고 이 음식과 잘 어울리는 와인 특성을 추출해주세요:
            {{
            "food_analysis": "언급된 음식 분석",
            "extracted_preferences": {{
                "type": "White|Red|Sparkling|Rosé|Dessert|Fortified",
                "price": 가격(원),
                "abv": 알코올도수,
                "rating": 평점(1-5),
                "bold": 0-100(100에 가까울수록 무거움),
                "sweet": 0-100(100에 가까울수록 달달함),
                "acidic": 0-100(100에 가까울수록 산도 높음),
                "tannic": 0-100(100에 가까울수록 탄닌 높음),
                "fizzy": 0-100(100에 가까울수록 탄산 강함)
            }},
            "ai_response": "음식과 와인 페어링에 대한 설명"
            }}
        """

    @staticmethod
    def get_wine_to_food_prompt(message: str, context_str: str) -> str:
        """와인 기반 음식 추천 프롬프트"""
        return f"""
            사용자가 와인에 어울리는 음식을 요청했습니다.

            대화 맥락:
            {context_str}

            현재 요청: "{message}"

            와인을 분석하고 어울리는 음식을 추천해주세요:
            {{
            "wine_analysis": "언급된 와인 분석",
            "food_suggestions": [
                {{"name": "음식명", "reason": "추천 이유"}},
                {{"name": "음식명", "reason": "추천 이유"}}
            ],
            "ai_response": "와인-음식 페어링 설명"
            }}
        """

    @staticmethod
    def get_wine_knowledge_prompt(message: str) -> str:
        """와인 지식 질문 프롬프트"""
        return f"""
            사용자가 와인에 대한 지식을 요청했습니다: "{message}"

            와인 전문가로서 정확하고 이해하기 쉽게 설명하고, 마지막에 자연스럽게 와인 추천으로 연결해주세요.

            JSON 형식으로 응답:
            {{
            "knowledge_explanation": "와인 지식 설명",
            "ai_response": "설명 + 추천 연결 멘트",
            "wine_connection": "어떤 와인을 찾고 계신지 질문"
            }}
        """

    @staticmethod
    def get_general_to_wine_prompt(message: str) -> str:
        """일반 대화를 와인으로 연결하는 프롬프트"""
        return f"""
            사용자의 메시지를 분석하여 상황과 분위기를 파악하고, 자연스럽게 와인 추천으로 연결해주세요: "{message}"

            - 상황/분위기를 공감하며 응답
            - 해당 상황에 어울리는 와인 스타일을 간단히 언급
            - 언급한 스타일과 어울리는 와인 추천 여부를 묻는 자연스러운 질문으로 마무리
            - 구체적인 와인명은 제시하지 않음

            JSON 형식으로 응답:
            {{
            "ai_response": "자연스러운 와인 추천 제안"
            }}
        """