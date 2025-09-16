package com.project.back.common.exception;

import com.project.back.common.entity.BaseResponseStatus;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;


public class OAuth2Exception extends BaseException{
    private final String originalErrorCode;
    public OAuth2Exception(BaseResponseStatus status, String originalErrorCode) {
        super(status);
        this.originalErrorCode = originalErrorCode;
    }

    public static OAuth2Exception from(AuthenticationException exception) {
        if (exception instanceof OAuth2AuthenticationException oauth2Exception) {
            String errorCode = oauth2Exception.getError().getErrorCode();
            BaseResponseStatus status = mapErrorCode(errorCode);
            return new OAuth2Exception(status, errorCode);
        }
        return new OAuth2Exception(BaseResponseStatus.OAUTH2_UNKNOWN_ERROR, "unknown");
    }

    private static BaseResponseStatus mapErrorCode(String errorCode) {
        return switch (errorCode) {
            case "access_denied" -> BaseResponseStatus.OAUTH2_ACCESS_DENIED;
            case "invalid_request" -> BaseResponseStatus.OAUTH2_INVALID_REQUEST;
            case "invalid_client" -> BaseResponseStatus.OAUTH2_INVALID_CLIENT;
            case "invalid_grant" -> BaseResponseStatus.OAUTH2_INVALID_GRANT;
            case "unauthorized_client" -> BaseResponseStatus.OAUTH2_UNAUTHORIZED_CLIENT;
            case "unsupported_grant_type" -> BaseResponseStatus.OAUTH2_UNSUPPORTED_GRANT_TYPE;
            case "invalid_scope" -> BaseResponseStatus.OAUTH2_INVALID_SCOPE;
            case "server_error" -> BaseResponseStatus.OAUTH2_SERVER_ERROR;
            case "temporarily_unavailable" -> BaseResponseStatus.OAUTH2_TEMPORARILY_UNAVAILABLE;
            default -> BaseResponseStatus.OAUTH2_UNKNOWN_ERROR;
        };
    }
}
