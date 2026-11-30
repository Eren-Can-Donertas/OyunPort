# Test sonuçları (final kanıtı)

- **Tarih:** 30 Kasım 2026
- **Kod tabanı:** commit `5819484` + bu dosyanın yanında listelenen, henüz commit edilmemiş güvenlik düzeltmesi
  (JWT_SECRET politikası; bkz. §4). Testler bu çalışma ağacı üzerinde çalıştırılmıştır.
- **Ortam:** Linux 7.0.0-43, Docker 29.7.1, Compose v5.4.0, PostgreSQL 16.14, Java 21 (konteyner), Node 22, Python 3.12.
- Her satır bu tarihte gerçekten çalıştırılmış bir komutun sonucudur. Yazan testler canlı veritabanında değil;
  Testcontainers (geçici PostgreSQL) veya izole `oyunport-audit` Compose projesi (ayrı volume, portlar 18080/18081/55443) üzerinde çalıştı.

## 1. Özet

| Paket | Komut | Sonuç |
|---|---|---|
| Backend tüm testler (74 entegrasyon + 12 yeni JWT testi) | `scripts/mvn.sh test` | **86 test: 86 PASS, 0 FAIL, 0 hata, 0 atlandı** (Maven 23,8 s) |
| Frontend birim + `tsc` + `vite build` (temiz `node:22-alpine`) | `npm ci && npm test && npm run build` | **33/33 PASS**, derleme hatasız |
| Uçtan uca duman testi (izole yığın, tam veri, nginx üzerinden) | `python3 scripts/e2e_smoke.py --base http://127.0.0.1:18080` | **22/22 PASS** |
| Ek uçtan uca senaryolar (kayıt, DLC, yetkisiz erişim, paralel ödeme...) | denetim betiği, izole yığın | **18/18 PASS** |
| JWT güvenlik kontrolü — izole yığın (müşteri + admin) | `python3 scripts/jwt_security_check.py --base http://127.0.0.1:18080 --old-token-file … --login …` | **9/9 PASS** ve **9/9 PASS** |
| JWT güvenlik kontrolü — canlı yığın (yalnızca giriş + GET) | `python3 scripts/jwt_security_check.py --base http://127.0.0.1:8080 …` | **9/9 PASS** ve **9/9 PASS** |
| Canlı veri tutarlılığı (salt okuma) | `psql … < datagen/sql/30_validate.sql` (`default_transaction_read_only=on`) | **17/17 OK** |

## 2. JWT güvenlik testleri (istenen 7 madde)

| # | Test | Yöntem | Beklenen | Gerçek | Durum |
|---|---|---|---|---|---|
| 1 | JWT_SECRET yoksa backend başlamaz | (a) `JwtStartupTest.failsWithoutSecret` (Spring bağlamı); (b) izole yığında backend, JWT_SECRET içermeyen env dosyasıyla `docker compose -p oyunport-audit --env-file … up -d --no-deps --force-recreate backend` | Bağlam açılmaz; konteyner hata ile çıkar | (a) PASS; (b) konteyner `exited`, çıkış kodu 1, log: `JWT_SECRET geçersiz: tanımlı değil veya boş.`; `/api/health` erişilemez | **PASS** |
| 2 | Varsayılan secret ile başlamaz | (a) `JwtStartupTest.failsWithPublishedDefault`; (b) izole yığın, eski yayımlanmış varsayılan değerle; (c) `.env.example` yer tutucusuyla | Başlamaz; mesaj değeri göstermez | (a) PASS; (b) çıkış kodu 1, `…depoda daha önce yayımlanmış varsayılan değer kullanılamaz.`; (c) çıkış kodu 1, `…yer tutucu (placeholder) değer gibi görünüyor.`; loglarda değer geçme sayısı 0 | **PASS** |
| 3 | Güçlü secret ile başlar | (a) `JwtStartupTest.startsWithStrongSecret`; (b) izole yığın, `scripts/setup-env.sh` ile üretilen değer | Sağlıklı başlar | (a) PASS; (b) `running healthy`, `/api/health` 200; logda değer 0 | **PASS** |
| 4 | Eski varsayılan secret ile sahte ADMIN token reddedilir | `scripts/jwt_security_check.py` (izole ve canlı) | 401 | `/api/admin/reports/definitions` 401, `/api/admin/products` 401 (her iki yığında) | **PASS** |
| 5 | Eski secret ile müşteri kimliğine bürünme başarısız | aynı betik, `sub=2` (demo müşteri) sahte token | 401 | `/api/orders`, `/api/library`, `/api/me` → 401 (her iki yığında); ek olarak `alg=none` token 401 | **PASS** |
| 6 | Yeni secret ile normal giriş ve yetkili işlemler | aynı betik `--login`; e2e duman testi; ek senaryolar | 200 | müşteri: giriş 200, `/api/library` 200, `/api/me` 200; admin: `/api/admin/reports/definitions` 200; e2e 22/22 | **PASS** |
| 6b | Anahtar değişince eski meşru token geçersiz | düzeltme öncesi yapılandırmada alınmış gerçek token, düzeltme sonrası `--old-token-file` | 401 | 401 (izole ve canlı yığında) | **PASS** |
| 7 | Regresyon: backend, frontend, E2E | §1 | hepsi PASS | 86/86, 33/33, 22/22, 18/18 | **PASS** |

**Düzeltme öncesi referans (aynı betik, 30.11.2026):** canlı ve izole yığında 6 kontrolün 5'i **FAIL** —
sahte ADMIN token'ı ile admin uç noktaları **200**, sahte müşteri token'ı ile demo kullanıcının siparişleri/kütüphanesi/profili **200**
(yalnızca `alg=none` reddediliyordu). Düzeltme sonrası aynı kontroller 401 döndürüyor.

### setup-env.sh testleri (geçici dosyalarla)

| Durum | Sonuç |
|---|---|
| `.env` yokken çalıştırma | Şablondan oluşturuldu, izin `600`, JWT_SECRET 64 karakter base64url (42 farklı karakter); çıktıda değer geçme sayısı 0 |
| Tekrar çalıştırma | Geçerli değer korundu (idempotent) |
| `--rotate-jwt` | Değer değişti; çıktıda değer 0 |
| Eski varsayılan değeri içeren `.env` | Otomatik olarak yeni rastgele değerle değiştirildi |
| `--db-passwords`, volume mevcutken | Çıkış kodu 3; DB parolaları değiştirilmedi (mevcut roller korunur) |
| Üretilen dosyanın bash ile `source` edilmesi | Sorunsuz |

## 3. Backend test sınıfları (86)

| Sınıf | Test | Kapsam |
|---|---|---|
| CheckoutIT | 17 | T1/T2, başarısız ödeme + yeniden deneme, idempotency, DLC, çift satın alma, ROLLBACK, eşzamanlılık, UNIQUE son savunma, BR07, iptal, yetkisiz erişim |
| SchemaConstraintsIT | 18 | 18 tablo, FK davranışları, BR01–BR09 trigger/CHECK/UNIQUE (doğrudan SQL) |
| DbSecurityIT | 11 | roller, PUBLIC, RLS, rol yetki sınırları, SQL injection, hassas veri |
| ReportsIT | 7 | Q1–Q5 elle hesaplanmış değerlere karşı, view'lar, rapor API'si, EXPLAIN |
| AuthIT | 7 | kayıt, giriş, roller, sahte/bozuk token, profil |
| CatalogIT | 5 | filtreleme, sıralama, detay |
| LibraryReviewWishlistIT | 5 | oturum, yorum, istek listesi |
| AdminIT | 4 | katalog yönetimi |
| **JwtSecretPolicyTest** (yeni) | 8 | boş/tanımsız, yayımlanmış varsayılan, kısa, yer tutucu, tekrarlı değer, 200 rastgele anahtar kabul, mesajda değer yok, `.env.example` yer tutucusu reddi |
| **JwtStartupTest** (yeni) | 4 | secret yok → bağlam başlamaz; varsayılan → başlamaz; güçlü → başlar ve token üretir/doğrular; başka anahtarla imzalı token reddedilir |

Test başına ayrıntı 23.11 tarihli koşu için `docs/kanit/backend_testleri.md`; bu koşunun Surefire XML'leri
`backend/target/surefire-reports/` altında (Git'e dahil değildir).

## 4. Bu düzeltmede değişen/eklenen dosyalar (commit edilmedi)

| Dosya | Değişiklik |
|---|---|
| `backend/src/main/java/tr/edu/etu/oyunport/auth/JwtSecretPolicy.java` | **Yeni.** Başlangıç politikası |
| `backend/src/main/java/tr/edu/etu/oyunport/auth/JwtService.java` | Politika çağrısı (eski 32 bayt kontrolünün yerine) |
| `backend/src/main/resources/application.yml` | `JWT_SECRET` varsayılanı kaldırıldı (`${JWT_SECRET:}`) |
| `docker-compose.yml` | `JWT_SECRET: ${JWT_SECRET:-}` (varsayılan kaldırıldı) |
| `.env.example` | Yalnızca yer tutucu ve açıklama |
| `scripts/setup-env.sh` | **Yeni.** Güvenli rastgele anahtar üretimi / yenileme |
| `scripts/jwt_security_check.py` | **Yeni.** Güvenlik regresyon kontrolü |
| `backend/src/test/.../support/IntegrationTestBase.java` | Testler her koşuda rastgele JWT anahtarı kullanır |
| `backend/src/test/java/tr/edu/etu/oyunport/auth/JwtSecretPolicyTest.java`, `JwtStartupTest.java` | **Yeni** testler |
| `README.md` | Kurulum adımı ve JWT bölümü |

Yan etki: canlı yığında `.env` oluşturuldu (Git dışında, izin 600) ve backend yeni anahtarla yeniden başlatıldı;
**düzeltme öncesi verilmiş tüm oturum token'ları geçersizdir** (kullanıcılar yeniden giriş yapmalıdır).
Veritabanı, kullanıcı parolaları ve DB rol parolaları değişmedi (db konteyneri yeniden başlatılmadı).
