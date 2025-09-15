package com.project.back.common.config;

import com.project.back.auth.jwt.JwtVerificationFilter;
import com.project.back.auth.oauth.handler.OAuth2FailureHandler;
import com.project.back.auth.oauth.handler.OAuth2SuccessHandler;
import com.project.back.auth.oauth.service.GoogleOAuth2UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration
@RequiredArgsConstructor
public class SecurityConfig {
    private final GoogleOAuth2UserService googleOAuth2UserService;
    private final OAuth2SuccessHandler oAuth2SuccessHandler;
    private final OAuth2FailureHandler oAuth2FailureHandler;
    private final JwtVerificationFilter jwtVerificationFilter;


    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .csrf(csrf -> csrf.disable())
                .cors(Customizer.withDefaults()) // Cors 정책은 CorsConfigurationSource 등록 후 여기서 enable
                .sessionManagement(sm -> sm.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/api/v1/auth/logout").authenticated()
                        .requestMatchers("/").permitAll()
                        .anyRequest().authenticated()
                )
                // OAuth2 로그인
                .oauth2Login(oauth -> oauth
                        .userInfoEndpoint(u -> u.oidcUserService(googleOAuth2UserService))
                        .successHandler(oAuth2SuccessHandler)
                        .failureHandler(oAuth2FailureHandler)
                );
        // JWT 검증 필터 등록 (UsernamePasswordAuthenticationFilter 앞에 넣어야 함)
        http.addFilterBefore(jwtVerificationFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }

}
