import requests
import json
import os
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
import time
import logging
from .prompt_templates import PromptTemplates

class UserIntent(Enum):
    WINE_RECOMMENDATION = "wine_recommendation"
    FOOD_TO_WINE = "food_to_wine"
    WINE_TO_FOOD = "wine_to_food"
    WINE_KNOWLEDGE = "wine_knowledge"
    GENERAL_TO_WINE = "general_to_wine"

class LLMService:
    def __init__(self):
        self.api_url = os.getenv("GMS_API_URL", "https://gms.ssafy.io/gmsapi/api.openai.com/v1/chat/completions")
        self.api_key = os.getenv("GMS_KEY")
        self.model = os.getenv("GMS_MODEL", "gpt-4o")
        self.max_tokens = int(os.getenv("MAX_TOKENS", "1000"))
        self.temperature = 0.7
        self.max_retries = int(os.getenv("MAX_RETRIES", "3"))
        
        # 필수 환경변수 검증
        if not self.api_key:
            raise ValueError("GMS_KEY 환경변수가 설정되지 않았습니다.")
        if not self.api_url:
            raise ValueError("GMS_API_URL 환경변수가 설정되지 않았습니다.")
        
    def process_user_message(self, message: str, context: List[Dict]) -> Dict:
        """사용자 메시지를 처리하여 의도 분류 및 응답 생성"""
        
        # 1단계: 의도 분류
        intent = self._classify_intent(message, context)
        
        # 2단계: 의도별 처리
        if intent == UserIntent.WINE_RECOMMENDATION:
            return self._handle_wine_recommendation(message, context)
        # elif intent == UserIntent.FOOD_TO_WINE:
        #     return self._handle_food_to_wine(message, context)
        # elif intent == UserIntent.WINE_TO_FOOD:
        #     return self._handle_wine_to_food(message, context)
        # elif intent == UserIntent.WINE_KNOWLEDGE:
        #     return self._handle_wine_knowledge(message, context)
        else:  # GENERAL_TO_WINE
            return self._handle_general_to_wine(message, context)
    
    def _classify_intent(self, message: str, context: List[Dict]) -> UserIntent:
        """사용자 의도 분류"""
        context_str = self._format_context(context)
        prompt = PromptTemplates.get_intent_classification_prompt(message, context_str)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            intent_str = result.get("intent", "general_to_wine")
            
            # UserIntent enum으로 변환
            for intent in UserIntent:
                if intent.value == intent_str:
                    return intent
                    
            return UserIntent.GENERAL_TO_WINE  # 기본값
            
        except Exception as e:
            logging.error(f"의도 분류 실패: {e}")
            return UserIntent.GENERAL_TO_WINE
    
    def _handle_wine_recommendation(self, message: str, context: List[Dict]) -> Dict:
        """와인 추천 처리"""
        context_str = self._format_context(context)
        prompt = PromptTemplates.get_wine_recommendation_prompt(message, context_str)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            return {
                "intent": UserIntent.WINE_RECOMMENDATION.value,
                "extracted_preferences": result.get("extracted_preferences"),
                "ai_response": result.get("ai_response"),
                "needs_wine_recommendation": True
            }
        except Exception as e:
            logging.error(f"와인 추천 처리 실패: {e}")
            return self._create_fallback_response(message)
    
    def _handle_food_to_wine(self, message: str, context: List[Dict]) -> Dict:
        """음식 기반 와인 추천 처리"""
        context_str = self._format_context(context)
        prompt = PromptTemplates.get_food_to_wine_prompt(message, context_str)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            return {
                "intent": UserIntent.FOOD_TO_WINE.value,
                "food_analysis": result.get("food_analysis"),
                "extracted_preferences": result.get("extracted_preferences"),
                "ai_response": result.get("ai_response"),
                "needs_wine_recommendation": True
            }
        except Exception as e:
            logging.error(f"음식-와인 페어링 처리 실패: {e}")
            return self._create_fallback_response(message)
    
    def _handle_wine_to_food(self, message: str, context: List[Dict]) -> Dict:
        """와인 기반 음식 추천 처리"""
        context_str = self._format_context(context)
        prompt = PromptTemplates.get_wine_to_food_prompt(message, context_str)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            return {
                "intent": UserIntent.WINE_TO_FOOD.value,
                "wine_analysis": result.get("wine_analysis"),
                "food_suggestions": result.get("food_suggestions"),
                "ai_response": result.get("ai_response"),
                "needs_wine_recommendation": False
            }
        except Exception as e:
            logging.error(f"와인-음식 페어링 처리 실패: {e}")
            return self._create_fallback_response(message)
    
    def _handle_wine_knowledge(self, message: str, context: List[Dict]) -> Dict:
        """와인 지식 질문 처리"""
        prompt = PromptTemplates.get_wine_knowledge_prompt(message)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            return {
                "intent": UserIntent.WINE_KNOWLEDGE.value,
                "knowledge_explanation": result.get("knowledge_explanation"),
                "ai_response": result.get("ai_response"),
                "wine_connection": result.get("wine_connection"),
                "needs_wine_recommendation": False
            }
        except Exception as e:
            logging.error(f"와인 지식 처리 실패: {e}")
            return self._create_fallback_response(message)
    
    def _handle_general_to_wine(self, message: str, context: List[Dict]) -> Dict:
        """일반 대화를 와인으로 연결"""
        prompt = PromptTemplates.get_general_to_wine_prompt(message)
        
        try:
            response = self._call_gms_api(prompt)
            result = self._parse_json_response(response)
            return {
                "intent": UserIntent.GENERAL_TO_WINE.value,
                "ai_response": result.get("ai_response"),
                "needs_wine_recommendation": False
            }
        except Exception as e:
            logging.error(f"일반 대화 처리 실패: {e}")
            return self._create_fallback_response(message)
    
    def _call_gms_api(self, prompt: str) -> str:
        """GMS API 호출 (재시도 로직 포함)"""
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "developer",
                    "content": "당신은 와인 전문가입니다. 사용자의 요청을 정확히 분석하여 JSON 형식으로 응답해주세요."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }
        
        for attempt in range(self.max_retries):
            try:
                logging.info(f"GMS API 요청 페이로드: {json.dumps(payload, ensure_ascii=False)}")  # 디버깅용
                
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                response.raise_for_status()  # HTTP 에러 체크
                
                response_data = response.json()
                logging.info(f"GMS API 응답 구조: {json.dumps(response_data, ensure_ascii=False)}")
                
                # GMS API 응답에서 텍스트 추출
                return self._extract_text_from_response(response_data)
                
            except requests.exceptions.Timeout:
                logging.error(f"GMS API 타임아웃 (시도 {attempt + 1}/{self.max_retries})")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise Exception("API 호출 타임아웃")
                
            except requests.exceptions.RequestException as e:
                logging.error(f"GMS API 요청 실패 (시도 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise Exception(f"API 호출 실패: {e}")
                
            except Exception as e:
                logging.error(f"GMS API 호출 중 예상치 못한 에러 (시도 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(1)
                    continue
                raise
    
    def _extract_text_from_response(self, response_data: Any) -> str:
        """GMS API 응답에서 텍스트 추출"""
        try:
            # 표준 OpenAI 형식인 경우 (GMS API)
            if isinstance(response_data, dict) and 'choices' in response_data:
                if len(response_data['choices']) > 0:
                    message = response_data['choices'][0].get('message', {})
                    return message.get('content', '')
            
            # 응답이 리스트인 경우 (이전 로그에서 보인 구조)
            elif isinstance(response_data, list) and len(response_data) > 0:
                first_item = response_data[0]
                if isinstance(first_item, dict):
                    # content 배열에서 텍스트 추출
                    content = first_item.get('content', [])
                    if isinstance(content, list) and len(content) > 0:
                        text_content = content[0].get('text', '')
                        if text_content:
                            logging.info(f"추출된 텍스트: {text_content}")
                            return text_content
            
            # 기타 딕셔너리 형식
            elif isinstance(response_data, dict):
                if 'response' in response_data:
                    return response_data['response']
                elif 'output' in response_data:
                    return response_data['output']
            
            # 문자열인 경우
            elif isinstance(response_data, str):
                return response_data
            
            logging.error(f"예상치 못한 응답 구조: {json.dumps(response_data, ensure_ascii=False) if isinstance(response_data, (dict, list)) else str(response_data)}")
            raise ValueError("응답에서 텍스트를 추출할 수 없습니다")
            
        except Exception as e:
            logging.error(f"응답 파싱 실패: {e}, 응답: {json.dumps(response_data, ensure_ascii=False) if isinstance(response_data, (dict, list)) else str(response_data)}")
            raise
    
    def _parse_json_response(self, response_text: str) -> Dict:
        """API 응답에서 JSON 추출, 파싱 및 정제"""
        if not response_text or not isinstance(response_text, str):
            raise ValueError(f"유효하지 않은 응답: {response_text}")

        def _sanitize_data(data: Any) -> Any:
            """재귀적으로 NaN, Infinity, -Infinity를 None으로 변환"""
            if isinstance(data, dict):
                return {k: _sanitize_data(v) for k, v in data.items()}
            if isinstance(data, list):
                return [_sanitize_data(item) for item in data]
            if isinstance(data, float):
                # NaN, Infinity, -Infinity 체크
                if data != data or data == float('inf') or data == float('-inf'):
                    return None  # JSON null로 변환
            return data

        try:
            # 응답에서 JSON 부분 추출
            response_text = response_text.strip()
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("JSON 형식을 찾을 수 없음")

            json_str = response_text[start_idx:end_idx]
            
            # JSON 파싱
            parsed_data = json.loads(json_str)
            
            # 데이터 정제
            return _sanitize_data(parsed_data)
            
        except json.JSONDecodeError as e:
            logging.error(f"JSON 파싱 실패: {e}, 응답: {response_text}")
            raise
        except Exception as e:
            logging.error(f"응답 처리 및 정제 실패: {e}, 응답: {response_text}")
            raise
    
    def _format_context(self, context: List[Dict]) -> str:
        """대화 컨텍스트를 문자열로 포맷"""
        if not context:
            return "이전 대화 없음"
        
        formatted = []
        for msg in context[-5:]:  # 최근 5개만 사용
            role = "사용자" if msg['role'] == 'user' else "어시스턴트"
            formatted.append(f"{role}: {msg['content']}")
        
        return "\n".join(formatted)
    
    def _create_fallback_response(self, message: str) -> Dict:
        """LLM 처리 실패 시 기본 응답"""
        return {
            "intent": UserIntent.GENERAL_TO_WINE.value,
            "ai_response": "죄송합니다. 다시 한번 말씀해주시겠어요? 어떤 와인을 찾고 계신지 알려주시면 더 정확히 도와드릴 수 있습니다.",
            "extracted_preferences": None,
            "food_analysis": None,
            "wine_analysis": None,
            "food_suggestions": None,
            "knowledge_explanation": None,
            "wine_connection": None,
            "situation_analysis": None,
            "wine_suggestion": None,
            "needs_wine_recommendation": False,
            "error": True
        }