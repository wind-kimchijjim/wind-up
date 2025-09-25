package com.project.back.common.entity;

import lombok.AllArgsConstructor;
import lombok.Getter;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;

@Getter
@AllArgsConstructor
public enum BaseResponseStatus {

    /**
     * 200: 요청 성공
     **/
    SUCCESS(HttpStatus.OK, true, 200, "요청에 성공하였습니다."),
    CREATED(HttpStatus.CREATED, true, 201, "생성에 성공하였습니다."),
    /**
     * 400 : security 에러
     */
    WRONG_JWT_TOKEN(HttpStatus.UNAUTHORIZED, false, 401, "다시 로그인 해주세요"),
    NO_SIGN_IN(HttpStatus.UNAUTHORIZED, false, 402, "로그인을 먼저 진행해주세요"),
    NO_ACCESS_AUTHORITY(HttpStatus.FORBIDDEN, false, 403, "접근 권한이 없습니다"),
    DISABLED_USER(HttpStatus.FORBIDDEN, false, 404, "비활성화된 계정입니다. 계정을 복구하시겠습니까?"),
    FAILED_TO_RESTORE(HttpStatus.INTERNAL_SERVER_ERROR, false, 405, "계정 복구에 실패했습니다. 관리자에게 문의해주세요."),

    /**
     * OAuth security 에러
     */
    OAUTH2_ACCESS_DENIED(HttpStatus.UNAUTHORIZED, false, 407, "사용자가 OAuth2 권한 요청을 거부했습니다."),
    OAUTH2_INVALID_REQUEST(HttpStatus.BAD_REQUEST, false, 408, "OAuth2 요청이 잘못되었습니다. 설정을 확인해주세요."),
    OAUTH2_INVALID_CODE(HttpStatus.BAD_REQUEST, false, 417, "유효하지 않거나 만료된 인증 코드입니다."),
    OAUTH2_INVALID_CLIENT(HttpStatus.UNAUTHORIZED, false, 409, "OAuth2 클라이언트 정보가 올바르지 않습니다."),
    OAUTH2_INVALID_GRANT(HttpStatus.UNAUTHORIZED, false, 410, "OAuth2 권한 부여가 올바르지 않습니다."),
    OAUTH2_UNAUTHORIZED_CLIENT(HttpStatus.UNAUTHORIZED, false, 411, "OAuth2 클라이언트 권한이 없습니다."),
    OAUTH2_UNSUPPORTED_GRANT_TYPE(HttpStatus.BAD_REQUEST, false, 412, "지원하지 않는 OAuth2 권한 유형입니다."),
    OAUTH2_INVALID_SCOPE(HttpStatus.BAD_REQUEST, false, 413, "OAuth2 권한 범위가 올바르지 않습니다."),
    OAUTH2_SERVER_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, false, 414, "OAuth2 제공자 서버에 오류가 발생했습니다."),
    OAUTH2_TEMPORARILY_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, false, 415, "OAuth2 서비스가 일시적으로 사용할 수 없습니다."),
    OAUTH2_UNKNOWN_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, false, 416, "OAuth2 로그인 중 알 수 없는 오류가 발생했습니다."),
    OAUTH2_SUCCESS_HANDLER_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, false, 2002, "oauth2 로그인 처리 중 에러 발생"),

    /**
     * 900: 기타 에러
     */
    INTERNAL_SERVER_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, false, 900, "Internal server error"),
    SSE_SEND_FAIL(HttpStatus.INTERNAL_SERVER_ERROR, false, 901, "알림 전송에 실패하였습니다."),
    MAIL_SEND_FAIL(HttpStatus.INTERNAL_SERVER_ERROR, false, 902, "메일 전송에 실패하였습니다."),

    /**
     * 2000: users service error
     */
    // token
    TOKEN_NOT_VALID(HttpStatus.UNAUTHORIZED, false, 2001, "토큰이 유효하지 않습니다."),

    // Users
    DUPLICATED_USER(HttpStatus.CONFLICT, false, 2101, "이미 가입된 사용자입니다."),
    FAILED_TO_LOGIN(HttpStatus.UNAUTHORIZED, false, 2102, "아이디 또는 패스워드를 다시 확인하세요."),
    DUPLICATED_SOCIAL_USER(HttpStatus.CONFLICT, false, 2103, "이미 소셜 연동된 계정입니다."),
    DUPLICATED_SOCIAL_PROVIDER_USER(HttpStatus.CONFLICT, false, 2104, "계정에 동일한 플랫폼이 이미 연동되어있습니다"),
    NO_EXIST_USER(HttpStatus.NOT_FOUND, false, 2105, "존재하지 않는 사용자 정보입니다."),
    PASSWORD_SAME_FAILED(HttpStatus.BAD_REQUEST, false, 2106, "현재 사용중인 비밀번호 입니다."),
    PASSWORD_CONTAIN_NUM_FAILED(HttpStatus.BAD_REQUEST, false, 2107, "휴대폰 번호를 포함한 비밀번호 입니다."),
    PASSWORD_MATCH_FAILED(HttpStatus.BAD_REQUEST, false, 2108, "패스워드를 다시 확인해주세요."),
    NO_SUPPORTED_PROVIDER(HttpStatus.BAD_REQUEST, false, 2109, "지원하지 않는 플랫폼입니다"),
    DUPLICATED_NICKNAME(HttpStatus.CONFLICT, false, 2010, "이미 사용중인 닉네임입니다."),
    SAME_NICKNAME(HttpStatus.CONFLICT, false, 2011, "현재 사용중인 닉네임입니다."),
    INVALID_EMAIL_ADDRESS(HttpStatus.BAD_REQUEST, false, 2012, "이메일을 다시 확인해주세요."),
    FAILED_TO_SIGN_UP(HttpStatus.INTERNAL_SERVER_ERROR, false, 2013, "회원가입에 실패했습니다."),
    LOGINID_SAME_FAILED(HttpStatus.BAD_REQUEST, false, 2014, "현재 사용중인 아이디 입니다."),
    EMAIL_VERIFICATION_CODE_NOT_FOUND(HttpStatus.UNAUTHORIZED, false, 2015, "인증 코드가 만료되었거나 존재하지 않습니다."),
    EMAIL_VERIFICATION_CODE_MISMATCH(HttpStatus.UNAUTHORIZED, false, 2016, "인증 코드가 일치하지 않습니다."),
    EMAIL_NOT_VERIFIED(HttpStatus.UNAUTHORIZED, false, 2017, "이메일 인증코드를 검증해 주세요."),
    INVALID_BIRTHDATE(HttpStatus.CONFLICT, false, 2018, "생년월일이 올바르지 않습니다."),

    /**
     * 6000: api error
     */
    // Gpt
    GPT_API_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, false, 6001, "GPT API 호출에 실패했습니다."),

    /**
     * 7000: data error
     */
    NO_EXIST_WINE(HttpStatus.NOT_FOUND, false, 2105, "존재하지 않는 와인 정보입니다."),
    NOT_FOUND_CONVERSATION(HttpStatus.NOT_FOUND, false, 2106, "존재하지 않는 세션 정보입니다."); 

    private final HttpStatusCode httpStatusCode;
    private final boolean isSuccess;
    private final int code;
    private final String message;
}