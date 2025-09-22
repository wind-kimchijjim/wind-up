package com.project.back.common.handler;

import com.project.back.common.entity.BaseResponse;
import com.project.back.common.entity.BaseResponseStatus;
import com.project.back.common.exception.BaseException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.nio.file.AccessDeniedException;

@RestControllerAdvice
@Slf4j
public class BaseExceptionHandler {

    /**
     * 발생한 커스텀 예외 (BaseException)처리
     * @return BaseResponse<Void>
     */
    @ExceptionHandler(BaseException.class)
    protected ResponseEntity<BaseResponse<Void>> BaseError(BaseException e) {
        BaseResponse<Void> response = new BaseResponse<>(e.getStatus());
        log.error("BaseException -> {}({})", e.getStatus(), e.getStatus().getMessage(), e);
        return new ResponseEntity<>(response, response.httpStatus());
    }

    /**
     * security 인증 에러 아이디가 없거나 비밀번호가 틀린 경우 AuthenticationManager 에서 발생
     *
     * @return FAILED_TO_LOGIN 에러 response (Spring Security 인증 실패)
     */
//    @ExceptionHandler(BadCredentialsException.class)
//    protected ResponseEntity<BaseResponse<Void>> handleBadCredentialsException(BadCredentialsException e) {
//        BaseResponse<Void> response = new BaseResponse<>(BaseResponseStatus.FAILED_TO_LOGIN);
//        log.error("BadCredentialsException: ", e);
//        return new ResponseEntity<>(response, response.httpStatus());
//    }

    /**
     *  Spring Security 권한 부족. 접근 권한 부족 시 발생
     * @param e
     * @return BaseResponse<Void>
     */
    @ExceptionHandler(AccessDeniedException.class)
    protected ResponseEntity<BaseResponse<Void>> handleAccessDeniedException(AccessDeniedException e) {
        BaseResponse<Void> response = new BaseResponse<>(BaseResponseStatus.NO_ACCESS_AUTHORITY);
        log.warn("AccessDeniedException: {}", e.getMessage());
        return new ResponseEntity<>(response, response.httpStatus());
    }

    /**
     *  일반 런타임 예외 => Internal server error로 고정 응답
     * @param e
     * @return BaseResponse<Void>
     */
    @ExceptionHandler(RuntimeException.class)
    protected ResponseEntity<BaseResponse<Void>> RuntimeError(RuntimeException e) {
        BaseResponse<Void> response = new BaseResponse<>(BaseResponseStatus.INTERNAL_SERVER_ERROR);
        log.error("RuntimeException: ", e);
        for (StackTraceElement s : e.getStackTrace()) {
            System.out.println(s);
        }
        return new ResponseEntity<>(response, response.httpStatus());
    }
}
