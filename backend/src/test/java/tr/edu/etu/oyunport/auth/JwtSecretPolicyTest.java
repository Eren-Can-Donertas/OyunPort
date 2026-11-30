package tr.edu.etu.oyunport.auth;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/** JWT_SECRET başlangıç politikası (güvenlik düzeltmesi B1). Veritabanı gerektirmez. */
class JwtSecretPolicyTest {

    private static String strongSecret() {
        byte[] b = new byte[48];
        new SecureRandom().nextBytes(b);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(b);
    }

    @Test
    @DisplayName("JWT_SECRET tanımsız veya boşsa reddedilir")
    void missingOrBlankRejected() {
        assertThat(JwtSecretPolicy.violation(null)).contains("tanımlı değil");
        assertThat(JwtSecretPolicy.violation("")).contains("tanımlı değil");
        assertThat(JwtSecretPolicy.violation("   ")).contains("tanımlı değil");
    }

    @Test
    @DisplayName("Depoda yayımlanmış eski varsayılan değer reddedilir")
    void publishedDefaultRejected() {
        assertThat(JwtSecretPolicy.violation("oyunport-dev-jwt-secret-change-me-0123456789")).contains("yayımlanmış");
        assertThat(JwtSecretPolicy.violation(" oyunport-dev-jwt-secret-change-me-0123456789 ")).contains("yayımlanmış");
    }

    @Test
    @DisplayName("32 bayttan kısa anahtar reddedilir")
    void shortRejected() {
        assertThat(JwtSecretPolicy.violation("Kx9-Qm2_Lp7Zr4Tw8Yb1Nc6Vd3")).contains("32 bayt");
    }

    @Test
    @DisplayName("Yer tutucu ve çözülmemiş değişken değerleri reddedilir")
    void placeholderRejected() {
        assertThat(JwtSecretPolicy.violation("CHANGE_ME_run_scripts_setup-env.sh_abcdefghijk")).contains("yer tutucu");
        assertThat(JwtSecretPolicy.violation("<scripts/setup-env.sh ile üretilecek rastgele değer>")).contains("yer tutucu");
        assertThat(JwtSecretPolicy.violation("${JWT_SECRET}${JWT_SECRET}${JWT_SECRET}${JWT}")).contains("yer tutucu");
    }

    @Test
    @DisplayName("Rastgele olmayan (tekrarlı) değer reddedilir")
    void lowVarietyRejected() {
        assertThat(JwtSecretPolicy.violation("a".repeat(64))).contains("rastgele");
        assertThat(JwtSecretPolicy.violation("abababababababababababababababab12")).contains("rastgele");
    }

    @Test
    @DisplayName("setup-env.sh ile aynı biçimde üretilen 48 baytlık rastgele anahtar kabul edilir")
    void strongAccepted() {
        for (int i = 0; i < 200; i++) {
            String s = strongSecret();
            assertThat(JwtSecretPolicy.violation(s)).as("üretilen anahtar #%d", i).isNull();
        }
    }

    @Test
    @DisplayName("Hata mesajı anahtarın kendisini içermez")
    void messageDoesNotLeakSecret() {
        // Her biri farklı bir kuralı ihlal eder: kısa, yayımlanmış varsayılan, yer tutucu karakter.
        for (String s : new String[]{"gizli-kisa-anahtar", "oyunport-dev-jwt-secret-change-me-0123456789",
                                     "sizdirilmamasi-gereken-deger-123<"}) {
            assertThatThrownBy(() -> JwtSecretPolicy.validate(s))
                    .isInstanceOf(IllegalStateException.class)
                    .hasMessageStartingWith("JWT_SECRET geçersiz:")
                    .satisfies(e -> assertThat(e.getMessage()).doesNotContain(s));
        }
    }

    @Test
    @DisplayName(".env.example içindeki JWT_SECRET yer tutucusu backend tarafından reddedilir")
    void envExamplePlaceholderRejected() throws IOException {
        Path example = Path.of("../.env.example");
        assumeTrue(Files.exists(example), ".env.example bulunamadı (yalnızca backend dizini derleniyor)");
        Optional<String> value = Files.readAllLines(example).stream()
                .filter(l -> l.startsWith("JWT_SECRET="))
                .map(l -> l.substring("JWT_SECRET=".length()))
                .findFirst();
        assertThat(value).as(".env.example JWT_SECRET satırı").isPresent();
        assertThat(JwtSecretPolicy.violation(value.get())).isNotNull();
    }
}
