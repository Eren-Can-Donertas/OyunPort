# İş kuralı doğrulamaları: checkout, DLC, rollback, eşzamanlılık, RLS

Tarih: 30 Kasım 2026. Üç bağımsız kanıt katmanı kullanılmıştır:

1. **Entegrasyon testleri** (`scripts/mvn.sh test`, Testcontainers PostgreSQL 16; 86/86 PASS) — test adları aşağıda.
2. **Tam yığın uçtan uca kontroller** (izole `oyunport-audit` yığını, 300.000 siparişlik tam veri, nginx → backend → PostgreSQL):
   `scripts/e2e_smoke.py` 22/22 PASS ve ek senaryolar 18/18 PASS.
3. **Canlı veride salt okunur denetimler** (`datagen/sql/30_validate.sql`): 17/17 OK.

Durum sütunundaki her PASS bu tarihte çalıştırılmış bir test/komuta dayanır.

## 1. Satın alma akışı (T1/T2, rapor §7.1)

| Kural / senaryo | Kanıt | Gözlenen sonuç | Durum |
|---|---|---|---|
| T1: sepet → `STORE_ORDER(PENDING)` + kalemler; fiyat sunucuda `list_price`'tan | `CheckoutIT.successfulPurchaseEndToEnd`; e2e "T1: PENDING sipariş" | 201, status PENDING, kalem fiyatları DB'den | PASS |
| T2 başarılı: SUCCESS ödeme + her kalem için `LIBRARY_ENTRY` + `COMPLETED` tek transaction | aynı test; e2e; ek senaryo (ana oyun + DLC) | COMPLETED, tek SUCCESS, kalem başına kütüphane kaydı (ek senaryoda 2) | PASS |
| UC02: başarısız ödeme FAILED olarak saklanır, sipariş PENDING, kütüphane yok | `CheckoutIT.failedPaymentThenRetry`; e2e | FAILED kaydı; yeniden denemede `[FAILED, SUCCESS]` geçmişi | PASS |
| BR09: sipariş başına tek SUCCESS; SUCCESS ⇒ aynı transaction'da COMPLETED | `SchemaConstraintsIT.atMostOneSuccessfulPayment`, `orderStateMachine` | 23505 `uq_one_successful_payment`; `[BR09]` 23514 | PASS |
| BR04: ödeme tutarı = kalem toplamı | `CheckoutIT.paymentAmountMustMatchItems`; canlı denetim | yanlış tutar trigger ile reddedildi; canlıda 0 ihlal | PASS |
| BR07: T1 sonrası fiyat değişse de sipariş tutarı değişmez | `CheckoutIT.priceChangeDoesNotAffectPlacedOrder` | ödenen 200,00; güncel liste 299,00 | PASS |
| BR08: COMPLETED/CANCELLED sipariş değişmez | `CheckoutIT.completedAndCancelledOrdersAreFinal`; `SchemaConstraintsIT.completedOrderIsImmutable` | 409; DB `[BR08]`, `[BR07]`, `[BR09]` | PASS |
| Idempotency: aynı `request_key` / `checkout_key` | `CheckoutIT.paymentRequestKeyIdempotency`, `checkoutKeyIdempotency`; e2e | tek deneme, aynı sonuç (`replayed=true`); başka siparişte 409 | PASS |

## 2. DLC ön koşulu (BR05)

| Senaryo | Kanıt | Gözlenen | Durum |
|---|---|---|---|
| Ana oyun olmadan DLC sepeti/siparişi reddedilir | `CheckoutIT.dlcRequiresBaseGame`; ek senaryo | sepet `DLC_REQUIRES_BASE_GAME`; T1 422 | PASS |
| Ana oyun + DLC aynı sepette kabul (DLC önce gelse bile) | aynı test; ek senaryo | COMPLETED, 2 kütüphane kaydı | PASS |
| Ana oyuna önceden sahip olan DLC'yi tek başına alır | `CheckoutIT.dlcAfterOwningBaseGame` | COMPLETED | PASS |
| Servis atlansa bile DB, ana oyunsuz DLC sahipliğini commit etmez | `SchemaConstraintsIT.dlcOwnershipRequiresBaseGameAtDbLevel` | `[BR05]` 23514, 0 satır | PASS |
| DLC yalnızca BASE_GAME'e bağlanır | `SchemaConstraintsIT.dlcMustReferenceBaseGame`; `AdminIT.invalidProductsRejected` | 23503 `fk_dlc_base_game`; API 409 | PASS |
| Canlı veride ana oyunsuz DLC sahipliği | `30_validate.sql` | 0 ihlal (88.592 DLC sahipliği) | PASS |

## 3. ROLLBACK (rapor §8.4)

| Senaryo | Kanıt | Gözlenen | Durum |
|---|---|---|---|
| T2'de 1. kütüphane kaydından sonra kasıtlı hata | `CheckoutIT.rollbackLeavesNoPartialRecords` (test kancası `CheckoutHooks`) | HTTP 500; sipariş PENDING, 0 ödeme, 0 kütüphane; kanca kaldırılınca yeniden deneme COMPLETED | PASS |
| Commit anında ihlal eden transaction tamamen geri alınır | `SchemaConstraintsIT` (deferred trigger testleri), `AdminIT.invalidProductsRejected` | hatalı DLC ürününden geriye `product` satırı kalmadı | PASS |

Not: kasıtlı hata yalnızca test kancasıyla üretilebilir; üretim derlemesinde böyle bir kanca etkin değildir.

## 4. Eşzamanlılık ve çift satın alma (BR02)

| Senaryo | Kanıt | Gözlenen | Durum |
|---|---|---|---|
| Sahip olunan ürün için yeni sipariş | `CheckoutIT.doublePurchaseRejectedAtT1`; e2e; ek senaryo | 409 `ALREADY_OWNED` | PASS |
| Aynı ürünü içeren iki PENDING siparişten ikincisinin ödemesi | `CheckoutIT.secondPendingOrderWithSameProductRejected` | 409; ikinci sipariş PENDING, ödeme kaydı yok | PASS |
| İki eşzamanlı ödeme, kullanıcı satırı kilidi (`SELECT … FOR UPDATE`) | `CheckoutIT.concurrentPaymentsSerializedByUserLock` | ikinci istek `pg_locks`'ta beklerken görüldü; sonuç COMPLETED + 409; tek sahiplik | PASS |
| Servis kilidi atlanınca UNIQUE son savunma | `CheckoutIT.uniqueConstraintIsLastLineOfDefence` | ikinci transaction indekste bekledi, 23505 `uq_library_entry_user_product` | PASS |
| Tam veride iki iş parçacığıyla eşzamanlı ödeme | ek senaryo (izole yığın) | durum kodları `[200, 409]`, sahiplik = 1 | PASS |
| Canlı veride çift sahiplik | `30_validate.sql` | 0 | PASS |

## 5. Erişim güvenliği: RLS, roller, JWT

| Senaryo | Kanıt | Gözlenen | Durum |
|---|---|---|---|
| Müşteri başka kullanıcının siparişini göremez/ödeyemez/iptal edemez | `CheckoutIT.cannotAccessOtherUsersOrder`; ek senaryo | 404 | PASS |
| Başka kullanıcının kütüphane kaydına oturum/okuma | `LibraryReviewWishlistIT.sessionRestrictions`; ek senaryo | 404 | PASS |
| `app_customer` rolüyle doğrudan SQL: başka kullanıcının satırları | `DbSecurityIT.customerRowLevelSecurity` | 0 satır; başkasının siparişine UPDATE 0 satır | PASS |
| Kimliksiz bağlantı | `DbSecurityIT.noSessionIdentityNoRows` | müşteri tablolarında 0 satır, katalog açık | PASS |
| Başkası adına INSERT | `DbSecurityIT.customerCannotWriteForOthers` | `row-level security` ihlali | PASS |
| Müşteri yönetim tablosu/rapor view'ı | `DbSecurityIT.customerCannotTouchAdminObjects`; API 403 | 42501; 403 | PASS |
| `app_admin`, `reporting_readonly`, `data_loader` sınırları; PUBLIC yetkisiz | `DbSecurityIT` (5 test) | rapor §7.2 ile aynı | PASS |
| Eski varsayılan JWT anahtarıyla sahte ADMIN / müşteri token'ı | `scripts/jwt_security_check.py` (canlı ve izole) | 401 (düzeltme öncesi 200 idi) | PASS |
| Anahtar değişikliğinden önce verilmiş token | aynı betik `--old-token-file` | 401 | PASS |

## 6. Oynama oturumu ve yorum (BR06)

| Senaryo | Kanıt | Gözlenen | Durum |
|---|---|---|---|
| Sahip olunan ana oyunda oturum başlat/bitir, dakika kaydı | `LibraryReviewWishlistIT.playSessions`; ek senaryo | 201/200; tek açık oturum (409) | PASS |
| DLC için oturum | aynı + `SchemaConstraintsIT.playSessionRules` | 422; DB `[BR06]` | PASS |
| Sahip olunan ana oyuna yorum ekleme/güncelleme | `LibraryReviewWishlistIT.reviewUpsert`; ek senaryo | 200, tek yorum | PASS |
| Sahip olunmayan oyuna / DLC'ye yorum; puan 1–5 | `reviewRestrictions`; `SchemaConstraintsIT.reviewRules` | 403 / 422 / 400; DB `fk_review_ownership`, `fk_review_base_game`, `ck_review_rating` | PASS |
