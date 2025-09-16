package com.project.back.auth.oauth.handler;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.OAuth2Exception;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.authentication.AuthenticationFailureHandler;
import org.springframework.stereotype.Component;

import java.io.IOException;

@Component
@Slf4j
@RequiredArgsConstructor
public class OAuth2FailureHandler implements AuthenticationFailureHandler {

    private final ObjectMapper objectMapper;
    @Override
    public void onAuthenticationFailure(HttpServletRequest request,
                                        HttpServletResponse response,
                                        AuthenticationException exception) throws IOException, ServletException {
        log.error("OAuth2 인증 실패", exception);

        OAuth2Exception oauth2Exception = OAuth2Exception.from(exception);
        BaseResponseStatus status = oauth2Exception.getStatus();

        response.setStatus(status.getHttpStatusCode().value());
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write(objectMapper.writeValueAsString(oauth2Exception));
    }
}
