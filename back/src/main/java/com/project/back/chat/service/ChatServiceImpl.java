package com.project.back.chat.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.project.back.chat.dto.request.ChatMessageDto;
import com.project.back.chat.dto.request.WineFoodPairingRequest;
import com.project.back.chat.dto.request.WineRecommendationLikeRequest;
import com.project.back.chat.dto.request.WineRecommendationRequest;
import com.project.back.chat.dto.response.ChatSessionListResponseDto;
import com.project.back.chat.dto.response.ClientWineRecommendationResponse;
import com.project.back.chat.dto.response.WineRecommendationDto;
import com.project.back.chat.dto.response.WineRecommendationResponse;
import com.project.back.chat.repository.ConversationRepository;
import com.project.back.chat.repository.MessageRepository;
import com.project.back.chat.repository.QuestionAnswerRepository;
import com.project.back.chat.repository.RecommendWineRepository;
import com.project.back.common.domain.*;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.enums.MessageRole;
import com.project.back.common.enums.UserRole;
import com.project.back.common.exception.BaseException;
import com.project.back.wine.repository.WineRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import java.util.List;
import java.util.Comparator;
import java.util.stream.Collectors;

import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
@Slf4j
public class ChatServiceImpl implements ChatService{

    private final WebClient webClient;
    private final ChatRedisService chatRedisService;
    private final WineRepository wineRepository;
    private final ConversationRepository conversationRepository;
    private final MessageRepository messageRepository;
    private final RecommendWineRepository recommendWineRepository;
    private final QuestionAnswerRepository questionAnswerRepository;
    private final ObjectMapper objectMapper = new ObjectMapper()
            .setPropertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE);

    @Value("${python.service.url}")
    private String pythonServiceUrl;

    @Override
    public ClientWineRecommendationResponse getRecommendChat(String sessionId, WineRecommendationRequest request) {
        UUID sessionUUID = UUID.fromString(sessionId);
        Message savedQuestionMessage = messageRepository.save(Message.builder()
                        .conversationId(sessionUUID)
                        .content(request.getMessage())
                        .role(MessageRole.USER)
                .build()); // mysql 저장
        chatRedisService.saveUserMessage(sessionId, request.getMessage(), savedQuestionMessage.getId());

        // context에 대화 기록 추가
        List<ChatMessageDto> context = chatRedisService.getRecentChatHistory(sessionId, 8);
        WineRecommendationRequest wineRecommendationRequest = new WineRecommendationRequest(request.getMessage(), context);
        String endpoint = "/chat/recommend";
        ClientWineRecommendationResponse response = callWineRecommendationApi(endpoint, wineRecommendationRequest, sessionId, savedQuestionMessage.getId());

        // 응답 메세지 db에 저장

 // redis 저장
//        response.setMessageId(savedMessage.getId());

        return response;
    }

    @Override
    public List<ChatSessionListResponseDto> getChatSessionList(UUID userId) {
        List<Conversation> sessionList = conversationRepository.findAllByUserUuidOrderByUpdatedAtDesc(userId);

        return sessionList.stream()
                .map(conversation -> {
                    return ChatSessionListResponseDto.builder()
                            .sessionId(conversation.getSessionId().toString())
                            .title(conversation.getTitle())
                            .updatedAt(conversation.getUpdatedAt().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
                            .createdAt(conversation.getCreatedAt().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
                            .build();
                }).toList();
    }

    @Override
    public String getNewSessionId() {
        return UUID.randomUUID().toString();
    }

    @Override
    public String getNewSessionId(UUID userId) {
        UUID newSessionId = UUID.randomUUID();
        conversationRepository.save(Conversation.builder()
                        .title("제목 없음")
                        .userUuid(userId)
                        .sessionId(newSessionId)
                .build());
        return newSessionId.toString();
    }

    @Override
    public ClientWineRecommendationResponse getWineFoodRecommendChat(String sessionId, Long wineId) {
        Wine wine = wineRepository.findById(wineId)
                .orElseThrow(() -> {
                    return new BaseException(BaseResponseStatus.NO_EXIST_WINE);
                });
        WineFoodPairingRequest wineFoodPairingRequest = WineFoodPairingRequest.builder()
                .id(wine.getId())
                .name(wine.getName())
                .type(wine.getType())
                .region(wine.getRegion())
                .grapeVariety(wine.getGrapes())
                .vintage(wine.getVintage())
                .description(wine.getDescription())
                .abv(wine.getAbv())
                .sweet(wine.getSweet())
                .fizzy(wine.getFizzy())
                .bold(wine.getBold())
                .tannic(wine.getTannic())
                .acidic(wine.getAcidic())
                .pairings(wine.getPairings())
                .notes(wine.getNotes())
                .build();

        String endpoint = "/chat/recommend/food-paring";
        return callWineRecommendationApi(endpoint, wineFoodPairingRequest, sessionId, null);
    }

    @Override
    public void updateWineRecommendIsLike(WineRecommendationLikeRequest wineLike) {
        questionAnswerRepository.findByAnswerId(wineLike.getMessageId())
                .ifPresentOrElse(
                        qa -> {
                            qa.setIsLike(wineLike.getIsLike());
                            questionAnswerRepository.save(qa);
                        },
                        () -> questionAnswerRepository.save(
                                QuestionAnswer.builder()
                                        .answerId(wineLike.getMessageId())
                                        .isLike(wineLike.getIsLike())
                                        .build()
                        )
                );
    }

    private <T> ClientWineRecommendationResponse callWineRecommendationApi (String endpoint, T body, String sessionId, Long questionId) {
        UUID sessionUuid = UUID.fromString(sessionId);
        String jsonResponse = webClient.post()
                .uri(pythonServiceUrl + endpoint)
                .bodyValue(body)
                .retrieve()
                .bodyToMono(String.class)
                .block();

        WineRecommendationResponse pythonResponse;

        try {
            pythonResponse = objectMapper.readValue(jsonResponse, WineRecommendationResponse.class);
        } catch (JsonProcessingException e) {
            log.error("Failed to parse AI server response: {}", jsonResponse, e);
            throw new RuntimeException(e);
        }

        if (pythonResponse == null) {
            log.error("python response가 비어있음");
            throw new BaseException(BaseResponseStatus.INTERNAL_SERVER_ERROR);
        }
        // 응답 DB에 저장
        Message savedMessage = messageRepository.save(Message.builder()
                .conversationId(sessionUuid)
                .content(pythonResponse.getAiResponse())
                .role(MessageRole.ASSISTANT)
                .build());
        if(pythonResponse.getNeedsWineRecommendation()) {
            for(WineRecommendationDto wine: pythonResponse.getWineRecommendations()) {
                recommendWineRepository.save(RecommendWine.builder()
                        .chatMessageId(savedMessage.getId())
                        .wineId(wine.getWineId())
                        .build());
            }
        }

        questionAnswerRepository.save(QuestionAnswer.builder()
                .questionId(questionId)
                .answerId(savedMessage.getId())
                .build());

        chatRedisService.saveAiResponse(sessionId, pythonResponse.getAiResponse(), pythonResponse.getWineRecommendations(), savedMessage.getId());
        return ClientWineRecommendationResponse.builder()
                .messageId(savedMessage.getId())
                .aiResponse(pythonResponse.getAiResponse())
                .needsWineRecommendation(pythonResponse.getNeedsWineRecommendation())
                .wineRecommendations(pythonResponse.getWineRecommendations())
                .recommendationCount(pythonResponse.getRecommendationCount())
                .build();

    }

    @Override
    public List<ChatMessageDto> getRecentChatHistoryWithCursor(String sessionId, int cursor, int limit) {
        // 1. conversation 조회
        UUID sessionUuid = UUID.fromString(sessionId);
        Conversation conversation = conversationRepository.findBySessionId(sessionUuid)
                .orElseThrow(() -> {
                    log.error("해당 sessionId의 conversation이 존재하지 않음: {}", sessionId);
                    return new BaseException(BaseResponseStatus.NOT_FOUND_CONVERSATION);
                });

        // 2. cursor 기반으로 messages 조회
        List<Message> messages;
        Pageable pageable = PageRequest.of(0, limit); // Pageable로 선언

        if (cursor == 0) {
            // 첫 페이지 - 최신 메시지부터
            messages = messageRepository.findTopByConversationIdOrderByCreatedAtDesc(
                    sessionUuid,
                    pageable  // 캐스팅 없이 사용
            );
        } else {
            // cursor 이후 메시지들 조회
            messages = messageRepository.findByConversationIdAndIdLessThanOrderByCreatedAtDesc(
                    sessionUuid,
                    (long) cursor,
                    pageable  // 캐스팅 없이 사용
            );
        }

        // 3. DTO 변환 (시간순으로 정렬 - 오래된 것부터)
        return messages.stream()
                .sorted(Comparator.comparing(Message::getCreatedAt))
                .map(this::convertToChatMessageDto)
                .collect(Collectors.toList());
    }

    @Override
    public void deleteChatSession(UUID userId, String sessionId) {
        Conversation conversation = conversationRepository.findBySessionId(UUID.fromString(sessionId))
                .orElseThrow(() -> new IllegalArgumentException("해당 세션을 찾을 수 없습니다: " + sessionId));

        if (!conversation.getUserUuid().equals(userId)) {
            throw new SecurityException("해당 세션에 대한 삭제 권한이 없습니다.");
        }

        conversationRepository.delete(conversation);
        chatRedisService.deleteChatHistory(sessionId);
    }

    // DTO 변환 메서드
    private ChatMessageDto convertToChatMessageDto(Message message) {
        return ChatMessageDto.builder()
                .messageId(message.getId())
                .role(message.getRole().name())
                .content(message.getContent())
                .timestamp(message.getCreatedAt().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")))
                .build();
    }
}

