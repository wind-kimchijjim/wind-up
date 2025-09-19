from typing import Dict, List

class PromptTemplates:
    """LLM 프롬프트 템플릿 관리 클래스"""
    
    @staticmethod
    def get_intent_classification_prompt(message: str, context_str: str) -> str:
        """의도 분류 프롬프트"""
        return f"""
            다음 대화 맥락과 사용자 메시지를 보고 사용자의 의도를 정확히 분류해주세요.

            대화 맥락:
            {context_str}

            현재 사용자 메시지: "{message}"

            의도 분류 옵션:
            1. wine_recommendation: 와인 추천 요청 (예: "해변에서 마실 와인 추천해줘", "3만원대 레드와인 찾아줘")
            5. general_to_wine: 와인 추천 외의 대화이지만 와인으로 연결 가능 (예: "오늘 날씨 좋네", "친구 만나러 가")

            JSON 형식으로만 응답해주세요:
            {{"intent": "분류결과"}}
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
                "light_bold": 0-100(100에 가까울수록 무거움),
                "dry_sweet": 0-100(100에 가까울수록 달달함),
                "soft_acidic": 0-100(100에 가까울수록 산도 높음),
                "smooth_tannic": 0-100(100에 가까울수록 탄닌 높음),
                "gentle_fizzy": 0-100(100에 가까울수록 탄산 강함)
            }},
            "ai_response": "자연스러운 대화 응답 (추천 와인에 대한 설명)"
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
                "type": "추천 와인 타입",
                "price": 가격(원),
                "abv": 알코올도수,
                "rating": 평점(1-5),
                "light_bold": 0-100,
                "dry_sweet": 0-100,
                "soft_acidic": 0-100,
                "smooth_tannic": 0-100,
                "gentle_fizzy": 0-100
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
            사용자의 일반적인 메시지를 자연스럽게 와인 추천으로 연결해주세요: "{message}"

            상황이나 분위기를 파악하고 적절한 와인을 제안하세요. 

            JSON 형식으로 응답:
            {{
            "ai_response": "자연스러운 와인 제안"
            }}
        """