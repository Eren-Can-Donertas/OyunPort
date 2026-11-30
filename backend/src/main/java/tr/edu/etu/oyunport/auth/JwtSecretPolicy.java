package tr.edu.etu.oyunport.auth;

import java.nio.charset.StandardCharsets;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * JWT imzalama anahtarı (JWT_SECRET) için başlangıç denetimi.
 *
 * <p>Anahtar tanımsız, boş, 32 bayttan kısa, yer tutucu metin, depoda daha önce yayımlanmış varsayılan
 * değer veya açıkça rastgele olmayan bir dizi ise uygulama BAŞLAMAZ. Hata mesajı anahtarın kendisini
 * içermez. Güvenli değer üretimi: {@code scripts/setup-env.sh}.
 */
public final class JwtSecretPolicy {

    /** HS256 için en az 256 bit anahtar. */
    public static final int MIN_BYTES = 32;

    /** Dağıtımda en az bu kadar farklı karakter beklenir (64 karakterlik base64url çıktısında tipik değer ~40). */
    static final int MIN_DISTINCT_CHARS = 16;

    /**
     * Daha önce depoda yayımlanmış ve bu nedenle gizli olmayan değerler (commit ddee579 ve öncesi).
     * Bu değerler hiçbir koşulda kabul edilmez.
     */
    private static final Set<String> PUBLISHED_VALUES = Set.of(
            "oyunport-dev-jwt-secret-change-me-0123456789");

    /** Yer tutucu veya çözülmemiş değişken gibi görünen değerler. */
    private static final Pattern PLACEHOLDER = Pattern.compile(
            "(?i)(change[-_ ]?me|degistir|değiştir|placeholder|ornek|örnek|example|<|>|\\$\\{)");

    private JwtSecretPolicy() {}

    /** Geçersizse {@link IllegalStateException} fırlatır; mesaj anahtarı içermez. */
    public static void validate(String secret) {
        String problem = violation(secret);
        if (problem != null) {
            throw new IllegalStateException("JWT_SECRET geçersiz: " + problem
                    + " Uygulama güvenli bir JWT anahtarı olmadan başlatılmaz. Kurulum: scripts/setup-env.sh"
                    + " (ayrıntı: README §2).");
        }
    }

    /** Kuralı ihlal eden durumun açıklaması; geçerliyse {@code null}. */
    static String violation(String secret) {
        if (secret == null || secret.isBlank()) {
            return "tanımlı değil veya boş.";
        }
        if (PUBLISHED_VALUES.contains(secret.strip())) {
            return "depoda daha önce yayımlanmış varsayılan değer kullanılamaz.";
        }
        if (secret.getBytes(StandardCharsets.UTF_8).length < MIN_BYTES) {
            return "en az " + MIN_BYTES + " bayt olmalıdır.";
        }
        if (PLACEHOLDER.matcher(secret).find()) {
            return "yer tutucu (placeholder) değer gibi görünüyor.";
        }
        if (secret.chars().distinct().count() < MIN_DISTINCT_CHARS) {
            return "rastgele görünmüyor (çok az farklı karakter).";
        }
        return null;
    }
}
