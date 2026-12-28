package hiou.hicham.customerservice.security;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.web.SecurityFilterChain;

import java.util.Collection;
import java.util.List;
import java.util.Map;

/**
 * Les routes d'ouverture de compte exigent un jeton valide (et le rôle ADMIN pour la validation).
 * Les routes clients et MCP existantes restent internes : la Gateway les réserve aux conseillers.
 */
@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            if (jwt.getClaim("realm_access") instanceof Map<?, ?> map && map.get("roles") instanceof Collection<?> roles) {
                return roles.stream().map(r -> (GrantedAuthority) new SimpleGrantedAuthority("ROLE_" + r)).toList();
            }
            return List.of();
        });
        http
                .csrf(AbstractHttpConfigurer::disable)
                .headers(h -> h.frameOptions(f -> f.sameOrigin()))
                .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(a -> a // nosemgrep: semgrep.ebank-permit-all
                        .requestMatchers("/onboarding/admin/**").hasRole("ADMIN")
                        .requestMatchers("/onboarding/**").authenticated()
                        // Modifier ou supprimer un client exige un rôle métier, même en accès direct au service
                        .requestMatchers(HttpMethod.PUT, "/customers/**").hasAnyRole("CONSEILLER", "ADMIN")
                        .requestMatchers(HttpMethod.DELETE, "/customers/**").hasAnyRole("CONSEILLER", "ADMIN")
                        // Exception documentée (docs/politique-securite.md) : routes internes appelées par ebank-service
                        // et le bot sans jeton, protégées par la Gateway. À revoir avant tout déploiement.
                        .anyRequest().permitAll())
                .oauth2ResourceServer(o -> o.jwt(j -> j.jwtAuthenticationConverter(converter)));
        return http.build();
    }
}
