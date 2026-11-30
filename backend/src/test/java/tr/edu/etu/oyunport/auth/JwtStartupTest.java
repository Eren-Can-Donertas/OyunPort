package tr.edu.etu.oyunport.auth;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import tr.edu.etu.oyunport.config.OyunPortProperties;

import java.security.SecureRandom;
import java.util.Base64;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Spring bağlamı düzeyinde başlangıç reddi: JwtService bean'i güvenli olmayan anahtarla oluşturulamaz,
 * dolayısıyla uygulama bağlamı açılmaz. (Docker düzeyindeki aynı doğrulama: docs/final-evidence/test-results.md.)
 */
class JwtStartupTest {

    @Configuration
    @EnableConfigurationProperties(OyunPortProperties.class)
    @Import(JwtService.class)
    static class Ctx {}

    private final ApplicationContextRunner runner = new ApplicationContextRunner()
            .withUserConfiguration(Ctx.class)
            .withPropertyValues("oyunport.jwt.ttl-minutes=60");

    @Test
    @DisplayName("JWT_SECRET yoksa uygulama bağlamı başlamaz")
    void failsWithoutSecret() {
        runner.run(ctx -> {
            assertThat(ctx).hasFailed();
            assertThat(ctx.getStartupFailure()).rootCause().hasMessageContaining("JWT_SECRET geçersiz");
        });
    }

    @Test
    @DisplayName("Eski yayımlanmış varsayılan anahtarla uygulama bağlamı başlamaz; mesaj anahtarı içermez")
    void failsWithPublishedDefault() {
        String old = "oyunport-dev-jwt-secret-change-me-0123456789";
        runner.withPropertyValues("oyunport.jwt.secret=" + old).run(ctx -> {
            assertThat(ctx).hasFailed();
            assertThat(ctx.getStartupFailure()).rootCause()
                    .hasMessageContaining("yayımlanmış")
                    .satisfies(e -> assertThat(e.getMessage()).doesNotContain(old));
        });
    }

    @Test
    @DisplayName("Güçlü rastgele anahtarla bağlam başlar ve token üretip doğrular")
    void startsWithStrongSecret() {
        byte[] b = new byte[48];
        new SecureRandom().nextBytes(b);
        String strong = Base64.getUrlEncoder().withoutPadding().encodeToString(b);
        runner.withPropertyValues("oyunport.jwt.secret=" + strong).run(ctx -> {
            assertThat(ctx).hasNotFailed();
            JwtService jwt = ctx.getBean(JwtService.class);
            var user = new AuthUser(42, "a@b.co", "Test", java.util.Set.of("CUSTOMER"));
            assertThat(jwt.parse(jwt.issue(user).token())).contains(user);
        });
    }

    @Test
    @DisplayName("Başka anahtarla (ör. eski varsayılan) imzalanmış token yeni anahtarla doğrulanmaz")
    void tokenFromOtherKeyRejected() {
        byte[] b = new byte[48];
        new SecureRandom().nextBytes(b);
        String strongA = Base64.getUrlEncoder().withoutPadding().encodeToString(b);
        new SecureRandom().nextBytes(b);
        String strongB = Base64.getUrlEncoder().withoutPadding().encodeToString(b);
        String[] tokenFromA = new String[1];
        runner.withPropertyValues("oyunport.jwt.secret=" + strongA).run(ctx ->
                tokenFromA[0] = ctx.getBean(JwtService.class)
                        .issue(new AuthUser(1, "x@y.zz", "Admin", java.util.Set.of("ADMIN"))).token());
        runner.withPropertyValues("oyunport.jwt.secret=" + strongB).run(ctx ->
                assertThat(ctx.getBean(JwtService.class).parse(tokenFromA[0])).isEmpty());
    }
}
