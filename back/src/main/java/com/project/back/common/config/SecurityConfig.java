package com.project.back.common.config;

import com.project.back.auth.jwt.JwtVerificationFilter;
import com.project.back.auth.oauth.handler.OAuth2FailureHandler;
import com.project.back.auth.oauth.handler.OAuth2SuccessHandler;
import com.project.back.auth.oauth.service.GoogleOAuth2UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

import java.util.List;

@Configuration
@RequiredArgsConstructor
public class SecurityConfig {

    private final GoogleOAuth2UserService googleOAuth2UserService;
    private final OAuth2SuccessHandler oAuth2SuccessHandler;
    private final OAuth2FailureHandler oAuth2FailureHandler;
    private final JwtVerificationFilter jwtVerificationFilter;

    // CORS 설정을 Security가 참조할 수 있도록 Bean 등록
    @Bean
    public CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration c = new CorsConfiguration();

        // 운영/개발 도메인 명시
        c.setAllowedOrigins(List.of(
                "https://j13e201.p.ssafy.io",
                "http://localhost:5173"
        ));
        c.setAllowedMethods(List.of("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"));
        c.setAllowedHeaders(List.of("Authorization", "Content-Type", "X-Requested-With", "Accept", "Origin"));
        c.setExposedHeaders(List.of("Authorization"));
        c.setAllowCredentials(true);
        c.setMaxAge(3600L);

        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/**", c);
        return source;
    }

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .csrf(csrf -> csrf.disable())
                .cors(cors -> cors.configurationSource(corsConfigurationSource()))
                .sessionManagement(sm -> sm.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        // 프리플라이트는 전면 허용
                        .requestMatchers(HttpMethod.OPTIONS, "/**").permitAll()
                        .requestMatchers("/api/v1/auth/**").permitAll()
                        // 보호/공개 엔드포인트 정책
                        .requestMatchers(HttpMethod.GET, "/api/v1/chat/sessions").authenticated()
                        .requestMatchers(HttpMethod.DELETE, "/api/v1/chat/sessions").authenticated()
                        .requestMatchers("/").permitAll()
                        .anyRequest().permitAll()
                );
                // OAuth2 로그인
//                .oauth2Login(oauth -> oauth
//                        .userInfoEndpoint(u -> u.oidcUserService(googleOAuth2UserService))
//                        .successHandler(oAuth2SuccessHandler)
//                        .failureHandler(oAuth2FailureHandler)
//                );

        // JWT 검증 필터는 UsernamePasswordAuthenticationFilter 앞에
        http.addFilterBefore(jwtVerificationFilter, UsernamePasswordAuthenticationFilter.class);

        return http.build();
    }
}
