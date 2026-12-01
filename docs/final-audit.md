# OyunPort — Final Öncesi Teknik Denetim Raporu

**Denetim tarihi:** 30 Kasım 2026 · **Güncelleme:** 30 Kasım 2026 (JWT güvenlik düzeltmesi sonrası, §12) · **Final teslim:** 3 Aralık 2026, 23:59
**Denetlenen sürüm:** `main` @ `5819484` (ilk denetimde çalışma ağacı temizdi). Güncelleme, bu commit üzerine henüz commit edilmemiş güvenlik düzeltmesini kapsar (§12).

Bu rapordaki her sonuç bu denetimde gerçekten çalıştırılan bir komuta dayanır. Çalıştırılamayan veya
bu denetimde tekrar edilmeyen her şey açıkça **BLOCKED** ya da "denetimde tekrar edilmedi" olarak işaretlenmiştir.
Rapora parola, token veya gizli anahtar yazılmamıştır.

> **Not (1 Aralık 2026):** Bu belge 30 Kasım 2026 durumunun kaydıdır. Sonrasında diyagramlar Graphviz ile yeniden
> üretilmiş (`45ea07a`), normalizasyon değerlendirmesi düzeltilmiştir (16 tablo BCNF; 2 tabloda gerekçeli fazlalık).
> Güncel durum: `docs/final-review/FINAL_REVIEW.md`, `docs/NORMALIZASYON.md`, `docs/final-evidence/evidence-manifest.md`.

---

## 1. Yönetici özeti

| Alan | Durum |
|---|---|
| Uygulama çalışıyor mu (belgelenmiş yöntemle)? | **Evet.** `docker compose up -d --build` → db, backend, web sağlıklı; Flyway 6 migration'ı doğruladı; JDBC havuzları `app_customer` ve `app_admin` rolleriyle bağlı |
| Otomatik testler | İlk denetim: backend 74/74, frontend 33/33, e2e 22/22, ek senaryolar 18/18. **Güncelleme sonrası: backend 86/86 (12 yeni JWT testi), frontend 33/33, e2e 22/22, ek senaryolar 18/18, JWT güvenlik kontrolü 9/9 (canlı ve izole)** |
| İstenen 10 fonksiyonel/DB senaryosu | **10/10 PASS** (bkz. §5) |
| STORE_ORDER ≥ 250.000 | **Evet: 300.004** (hedef 300.000) |
| Veri tutarlılığı | 17 iş kuralı denetimi, canlı veritabanında ve sıfırdan yüklenen kopyada **0 ihlal** |
| Q1–Q5 | Mevcut; hepsi ≥ 3 tablo, alt sorgu/CTE ve GROUP BY/HAVING veya pencere fonksiyonu içeriyor; raporla aynı tablo kümeleri |
| İndeks ölçümleri | Aynı veri ve parametrelerle **yeniden üretildi**; tüm deneylerde yön ve plan türü aynı |
| Kritik bulgu | Güvenlik (YÜKSEK, B1): herkese açık varsayılan `JWT_SECRET` ile sahte ADMIN token'ı kabul ediliyordu. **KAPATILDI** (§12): varsayılan kaldırıldı, güvensiz anahtarla backend başlamıyor, canlı yığında sahte token'lar 401 |
| Teslim eksikleri | **Final rapor belgesi (PDF/DOCX) yok** (ayrıca hazırlanacak). EER ve ilişkisel şema PNG'leri üretildi ve doğrulandı (`docs/final-evidence/eer.png`, `schema.png`) |

**Karar (güncel):** Uygulama, veritabanı, veri ve ölçümler teknik olarak final teslimine hazırdır; kritik güvenlik bulgusu
B1 giderilmiş ve testlerle doğrulanmıştır; şema görüntüleri üretilmiştir. Kalan: final rapor belgesi.

---

## 2. Kapsam, yöntem ve güvenlik kurallarına uyum

- **Canlı veritabanı** (`oyunport_pgdata` volume'u): yalnızca okundu. Tüm SQL denetimleri
  `default_transaction_read_only=on` oturumunda çalıştırıldı. HTTP düzeyinde canlı yığına yalnızca okuma istekleri gönderildi.
- **Yazan senaryolar** (checkout, ödeme, yorum, paralel ödeme) ve **indeks düşüren deneyler**, canlı veriye dokunmamak için
  ayrı bir Compose projesinde (`oyunport-audit`, kendi volume'u `oyunport-audit_pgdata`, portlar 18080/18081/55443)
  aynı seed'li veri sıfırdan yüklenerek çalıştırıldı. Backend testleri zaten Testcontainers ile geçici bir PostgreSQL'de çalışır.
- Çalıştırılmayanlar: `docker compose down -v`, `DROP DATABASE`, `git reset --hard`, `git clean -fd`, volume silme,
  büyük veri setinin yeniden üretilmesi (mevcut CSV'ler kullanıldı; manifest: full, seed 372, 23.11.2026).
- Depoda değiştirilen dosya yok; yalnızca bu rapor eklendi (commit edilmedi). Denetim betikleri ve ham çıktılar geçici
  scratchpad dizinindedir; önemli çıktılar bu rapora alınmıştır.

---

## 3. Repository ve ortam

| Öğe | Değer |
|---|---|
| Branch / commit | `main` · `5819484` (2 commit: `ddee579` ilk sürüm, `5819484` doküman düzeltmesi) |
| Çalışma ağacı | Temiz; `git fetch` sonrası `main...origin/main` = 0/0 |
| Uzak depo | `origin` (GitHub, public) |
| Ana makine | Linux 7.0.0-43, 16 çekirdek, 15 GB RAM |
| Araçlar | Docker 29.7.1, Compose v5.4.0, Python 3.12.3, Node 22.23.2, Java 21 (yalnızca JRE; backend Docker içinde derlenir) |
| Çalışan sürümler | PostgreSQL 16.14 (alpine), Spring Boot 3.5.16 / Java 21, React 18.3.1 + Vite 5.4.11, nginx 1.27 |
| Servis durumu (denetim başında) | 3 konteyner 6 gün önce durmuştu (büyük olasılıkla yeniden başlatma; çekirdek sürümü değişmiş). Belgelenmiş komutla başlatıldı |

**Repository yapısı:** `README.md` (kurulum), `docker-compose.yml`, `backend/` (Spring Boot, 8 entegrasyon test sınıfı),
`backend/src/main/resources/db/migration/V1–V6` (Flyway SQL), `frontend/` (React + Vite + TS, 4 birim test dosyası),
`db/init/` (db_admin önyükleme), `datagen/` (Python üretici + COPY yükleme + doğrulama SQL), `perf/` (indeks deneyleri ve ham sonuçlar),
`scripts/` (mvn.sh, e2e_smoke.py, screenshots.mjs, test_report.py), `docs/` (ara rapor ve tüm belgeler, `kanit/`).

---

## 4. Mimari ve çalışma durumu

```
Tarayıcı ─► web (nginx :8080, React SPA) ─/api─► backend (Spring Boot :8081)
                                                   ├─ customer-pool  → PostgreSQL rolü app_customer (RLS)
                                                   ├─ admin-pool     → PostgreSQL rolü app_admin
                                                   └─ Flyway         → PostgreSQL rolü db_admin (yalnızca migration)
                                                              ▼
                                                   db (PostgreSQL 16.14, veritabanı oyunport)
```

Doğrulama (canlı yığın, salt okuma):

| Kontrol | Sonuç |
|---|---|
| `GET :8080/api/health` (nginx üzerinden) | 200; `customerPool.dbRole = app_customer`, `adminPool.dbRole = app_admin`, PostgreSQL 16.14, 4.884 aktif ürün |
| `GET :8081/api/health` (backend doğrudan) | 200 |
| SPA | `index.html` içinde `<div id="root">` ve `/assets/index-Ulpx63uR.js`; temiz konteynerde yeniden derlenen paketin hash'i aynı (sunulan arayüz bu kaynaktan derlenmiş) |
| Flyway | "Successfully validated 6 migrations … Schema is up to date" |
| `pg_stat_activity` | 2 × `app_customer` (oyunport-customer-pool), 2 × `app_admin` (oyunport-admin-pool) |
| Temiz kurulum | İzole yığın boş volume ile başlatıldı: Flyway V1–V6 sıfırdan uygulandı, tüm servisler sağlıklı |

### 4.1 Ara rapor tasarımı ile uygulama karşılaştırması

| Öğe | Ara rapor | Uygulama | Durum |
|---|---|---|---|
| Tablolar | 18 tablo (§4.1, §4.3) | 18 tablo, sütunlar birebir aynı; `product_type` yok | Uyumlu |
| Specialization | total + disjoint, deferred constraint trigger | `trg_subtype_disjoint` + 3 deferred trigger | Uyumlu |
| ORDER_ITEM weak entity | PK (order_id, line_no), UQ (order_id, product_id) | Aynı | Uyumlu |
| Tek SUCCESS ödeme | kısmi UNIQUE indeks | `uq_one_successful_payment` | Uyumlu |
| LIBRARY_ENTRY | UQ (user, product), FK+UQ (order_id, line_no) | Aynı + kaynak tutarlılığı deferred trigger | Uyumlu |
| REVIEW | FK (user_id, base_game_id) → LIBRARY_ENTRY, FK → BASE_GAME | Aynı | Uyumlu |
| FK silme davranışları (§5) | RESTRICT / CASCADE tablosu | 22 FK, testle doğrulanıyor (`foreignKeyActionsMatchReport`) | Uyumlu |
| View'lar (§4.5) | 3 view | 3 + 9 ek (katalog puanı, açık yorumlar, rapor view'ları, Q1–Q5) | Uyumlu, genişletilmiş |
| Transaction (§7.1) | T1 / T2, kullanıcı satırı kilidi, idempotency | Aynı (`CheckoutService`) | Uyumlu |
| DB rolleri (§7.2) | 5 rol, PUBLIC REVOKE, RLS veya servis fonksiyonu | 5 rol, RLS (9 tablo, 17 politika) + 2 SECURITY DEFINER fonksiyon | Uyumlu |
| Sipariş durumu | PENDING / COMPLETED | + `CANCELLED` ve PENDING siparişi iptal akışı | **Farklı** (gerekçe: Ç2) |
| Sepet | Menüde var, şemada tablo yok | İstemci tarafı sepet + sunucu doğrulaması | **Farklı** (Ç1) |
| Bulk yükleme | COPY | RLS'li tablolarda COPY → TEMP tablo + `INSERT…SELECT` | **Farklı** (PostgreSQL kısıtı, Ç16) |
| Ek kısıtlar | — | tek açık oturum kısmi UQ, oturum edinimden önce başlayamaz, e-posta biçimi CHECK | Eklenti |
| Q2/Q4 eşikleri | belirtilmemiş | Q2 ≥ 25 satış / ilk 5; Q4 ≥ 20 sahip; Q5 ≥ 100 sahip (rapordaki gibi) | Karar (Ç14) |

Tüm farklar `docs/TASARIM_NOTLARI.md` (Ç1–Ç16) içinde gerekçeleriyle belgelidir. Belgelenmemiş bir sapma bulunmadı.

---

## 5. Test sonuçları

### 5.1 Test paketleri (bu denetimde çalıştırıldı)

| Paket | Komut | Sonuç |
|---|---|---|
| Backend entegrasyon (Testcontainers PostgreSQL 16, izole) | `scripts/mvn.sh test` | **74 test: 74 PASS, 0 FAIL, 0 hata, 0 atlandı** (Maven 22,1 s) |
| Frontend birim + tip denetimi + derleme (temiz `node:22-alpine`) | `npm ci && npm test && npm run build` | **33/33 PASS**; `tsc --noEmit` ve `vite build` hatasız |
| Uçtan uca duman testi (izole yığın, tam veri, nginx üzerinden) | `python3 scripts/e2e_smoke.py --base http://127.0.0.1:18080` | **22/22 PASS** |
| Ek uçtan uca senaryolar (izole yığın) | denetim betiği (aşağıdaki tablodaki satırlar) | **18/18 PASS** |
| Yükleme + 17 iş kuralı denetimi (izole yığın, sıfırdan) | `datagen/load.sh` (çıktıları scratchpad'e yönlendirilmiş kopya) | Yükleme 131 s; **17/17 OK** |
| Canlı veritabanı tutarlılık denetimi (salt okuma) | `psql … < datagen/sql/30_validate.sql` | **17/17 OK** |

Sınıf bazında: CheckoutIT 17, SchemaConstraintsIT 18, DbSecurityIT 11, ReportsIT 7, AuthIT 7, CatalogIT 5,
LibraryReviewWishlistIT 5, AdminIT 4 — hepsi PASS.

### 5.2 İstenen senaryolar — PASS / FAIL / BLOCKED

| # | Senaryo | Komut / test | Beklenen | Gerçek | Durum |
|---|---|---|---|---|---|
| 1 | Kayıt | `AuthIT.registerAssignsCustomerRoleAndHashesPassword`; ek senaryo | 201, rol CUSTOMER, BCrypt hash | 201, `[CUSTOMER]`, hash `$2…` | **PASS** |
| 1b | Aynı e-posta tekrar | `AuthIT.duplicateEmailRejected`; ek senaryo (büyük harfle) | 409 | 409 "Bu e-posta adresi zaten kayıtlı." | **PASS** |
| 1c | Giriş / yanlış parola / pasif hesap | `AuthIT.login`; ek senaryo | 200 / 401 / 403 | 200 / 401 / 403 | **PASS** |
| 1d | Rol bazlı erişim | `AuthIT.roleBasedAccess`; ek senaryo | anonim 401, müşteri admin'de 403 | 401, 403 | **PASS** |
| 2 | Katalog, ana oyun/DLC, filtreleme | `CatalogIT` (5); ek senaryo tür=DLC + publisher; canlı `GET /api/catalog/products` | filtreler doğru alt kümeyi döndürür | 5/5 PASS; ek: yalnızca o publisher'ın DLC'leri (5 kayıt); canlı 4.884 ürün | **PASS** |
| 3 | Başarılı checkout PENDING → COMPLETED + SUCCESS + LIBRARY_ENTRY | `CheckoutIT.successfulPurchaseEndToEnd`; duman testi; ek senaryo ana oyun + DLC | T1 PENDING, T2 COMPLETED, 1 SUCCESS, kalem başına kütüphane | T1 201 PENDING; T2 COMPLETED; ek: 2 kütüphane kaydı | **PASS** |
| 4 | Başarısız ödeme | `CheckoutIT.failedPaymentThenRetry`; duman testi | FAILED saklanır, sipariş PENDING, kütüphane yok; yeniden deneme mümkün | FAILED + PENDING; ödeme geçmişi `[FAILED, SUCCESS]` | **PASS** |
| 5 | Transaction hatasında ROLLBACK | `CheckoutIT.rollbackLeavesNoPartialRecords` | 1. kütüphane kaydından sonra kasıtlı hata → ödeme/kütüphane/durum değişikliği yok | 500; PENDING, 0 ödeme, 0 kütüphane; düzeltmeden sonra yeniden deneme COMPLETED | **PASS** (*) |
| 6a | Aynı ürünü tekrar satın alma | `CheckoutIT.doublePurchaseRejectedAtT1`, `secondPendingOrderWithSameProductRejected`; duman testi; ek senaryo | 409 ALREADY_OWNED | 409 ALREADY_OWNED | **PASS** |
| 6b | Paralel checkout | `CheckoutIT.concurrentPaymentsSerializedByUserLock`, `uniqueConstraintIsLastLineOfDefence`; ek senaryo (2 iş parçacığı, tam veri) | biri COMPLETED, diğeri reddedilir; tek sahiplik | Test: kilit beklemesi `pg_locks` ile görüldü; UNIQUE 23505. Ek: `[200, 409]`, sahiplik = 1 | **PASS** |
| 7 | Ana oyun olmadan DLC | `CheckoutIT.dlcRequiresBaseGame`; `SchemaConstraintsIT.dlcOwnershipRequiresBaseGameAtDbLevel`; ek senaryo | 422 (API) ve DB'de commit reddi | 422 DLC_REQUIRES_BASE_GAME; DB `[BR05]` 23514 | **PASS** |
| 8 | PLAY_SESSION ve REVIEW | `LibraryReviewWishlistIT` (5); ek senaryo | sahip olunan ana oyunda izinli; DLC'de / sahip olunmayanda red | oturum 201+200; DLC 422; yorum 200; sahipsiz 403 | **PASS** |
| 9 | Başka kullanıcının sipariş/kütüphane verisi | `CheckoutIT.cannotAccessOtherUsersOrder`; `DbSecurityIT.customerRowLevelSecurity`; ek senaryo (4 istek) | 404 (RLS görünmez), DB'de 0 satır | 404 ×4; RLS 0 satır, başkasının siparişini UPDATE 0 satır | **PASS** |
| 10 | PK, FK, UNIQUE, CHECK, trigger | `SchemaConstraintsIT` (18 test, doğrudan SQL) | her ihlal doğru SQLSTATE ve kısıt adıyla reddedilir | 18/18 PASS | **PASS** |
| 11 | DB rolleri ve yetkiler | `DbSecurityIT` (11); canlı katalog yetki matrisi (§8) | rapor §7.2 ile aynı | aynı | **PASS** |
| 12 | Q1–Q5 doğruluğu | `ReportsIT` (7, elle hesaplanmış beklenen değerler) | ör. Q1 payı 99,01 / 0,99; Q4 %75; Q5 %40 | 7/7 PASS | **PASS** |
| 13 | JWT gizli anahtarı güvenliği | `scripts/jwt_security_check.py` (izole ve canlı) | depodaki eski varsayılan anahtarla imzalanmış token **reddedilmeli** | İlk denetim: **200** (FAIL). Düzeltme sonrası: sahte ADMIN ve müşteri token'ları **401**, düzeltme öncesi verilmiş meşru token 401, yeni girişler 200 | **PASS** (düzeltme sonrası; §12) |
| 14 | Tarayıcı düzeyinde otomatik arayüz testi | — | — | Depoda otomatik tarayıcı test paketi yok; `scripts/screenshots.mjs` 23.11'de çalıştırılmış, bu denetimde tekrar edilmedi | **BLOCKED** (test yok) |
| 15 | Canlı veritabanında yazan senaryolar | — | — | Güvenlik kuralı gereği canlı veride çalıştırılmadı; aynı senaryolar izole kopyada PASS | **BLOCKED** (bilinçli) |

(*) ROLLBACK senaryosu, üretim derlemesinde bulunmayan bir test kancasıyla (`CheckoutHooks`) yalnızca entegrasyon testinde
tetiklenebilir; HTTP düzeyinde çalışan yığında kasıtlı hata üretilmesi mümkün değildir. Ayrıca `uniqueConstraintIsLastLineOfDefence`
servisi atlayıp iki eşzamanlı transaction'ın gerçek ROLLBACK davranışını doğrular.

### 5.3 Eksik testler

| Eksik | Etki | Öneri |
|---|---|---|
| Tarayıcı tabanlı otomatik E2E (Playwright vb.) | Arayüz regresyonları yalnızca elle/ekran görüntüsüyle yakalanır | Kritik akış için 1–2 Playwright testi (giriş → sepet → ödeme) veya demo öncesi `screenshots.mjs` + elle kontrol |
| Frontend sayfa/bileşen testleri | Yalnızca saf mantık (sepet, biçimlendirme) test ediliyor | İsteğe bağlı |
| CI (GitHub Actions) | Testler yalnızca yerelde çalışıyor | İsteğe bağlı: `scripts/mvn.sh test` ve `npm test` iş akışı |
| JWT anahtarı / süresi dolmuş token testi | B1 testle yakalanmadı | B1 düzeltmesiyle birlikte negatif test |
| Veri yükleme betiğinin otomatik testi | Yalnızca elle (iki kez) doğrulandı | `--scale small` ile Testcontainers'ta yükleme testi (isteğe bağlı) |
| Çok kullanıcılı yük testi | Eşzamanlılık yalnızca 2 ödemeyle sınanıyor | Kapsam dışı bırakılabilir; raporda sınır olarak belirtilmeli |

---

## 6. Şema nesneleri (canlı veritabanı, katalog sorgusu)

| Nesne | Sayı |
|---|---|
| Tablo (flyway hariç) | 18 |
| PRIMARY KEY | 18 |
| FOREIGN KEY | 22 |
| UNIQUE kısıtı | 8 |
| Kısmi UNIQUE indeks | 2 (`uq_one_successful_payment`, `uq_play_session_one_open`) |
| CHECK | 22 |
| Trigger (BEFORE) | 8 |
| Constraint trigger (DEFERRABLE INITIALLY DEFERRED) | 10 |
| View | 12 (3 rapor §4.5 + 2 katalog + 2 rapor yardımcı + Q1–Q5) |
| İndeks (toplam) | 41 |
| Fonksiyon | 15 (12 trigger fonksiyonu, `app_current_user_id`, `api_register_customer`, `api_login_lookup`) |
| RLS etkin tablo / politika | 9 / 17 |
| Flyway migration | 6 (V1–V6, hepsi başarılı) |

---

## 7. Veri

### 7.1 Gerçek satır sayıları (canlı veritabanı, `count(*)`)

| Tablo | Satır | Rapor §8.1 hedefi |
|---|---|---|
| app_user | 40.001 | 40.000 |
| app_role / user_role | 2 / 40.002 | — |
| publisher / developer / genre | 250 / 600 / 18 | — |
| product | 5.000 | 5.000 |
| base_game / dlc | 4.000 / 1.000 | ≈4.000 / ≈1.000 |
| product_genre / product_developer | 8.462 / 6.028 | — |
| **store_order** | **300.004** (COMPLETED 269.707 · PENDING 15.297 · CANCELLED 15.000) | 300.000 (≈270.000 tamamlanmış); **≥ 250.000 sağlandı** |
| order_item | 599.882 | ≈600.000 |
| payment_attempt | 351.018 (FAILED 81.311) | ≥ 300.000 |
| library_entry | 539.420 | ≈540.000 |
| play_session | 1.000.002 | 1.000.000 |
| review | 80.002 | 80.000 |
| wishlist | 150.000 | 150.000 |

Sentetik veriye göre fazlalık (+4 sipariş, +4 kütüphane, +2 oturum, +2 yorum), 23.11.2026'daki duman testi ve ekran görüntüsü
çalıştırmalarında demo kullanıcının yaptığı gerçek satın almalardır. İzole kopyaya sıfırdan yüklenen veri, manifest ile birebir aynıdır
(300.000 / 599.878 / 351.010 / 539.416 / 1.000.000).

### 7.2 Tutarlılık (canlı veritabanı, salt okuma)

- 17 iş kuralı denetiminin tamamı 0 ihlal (BR01, §4.2, BR02, BR04 ×5, BR05, BR06 ×4, BR09 ×2, §5 ×2).
- Tamamlanmış kalem sayısı = kütüphane kaydı: **539.420 = 539.420**.
- COMPLETED sipariş = SUCCESS ödeme: **269.707 = 269.707**.
- DLC sahipliği 88.592: ana oyun aynı siparişte 13.920 + daha önce edinilmiş 74.672 (toplam eşit; ön koşulsuz DLC yok).
- Açık oynama oturumu: 0. BR07 gösterimi: kalemlerin %30,1'inde satış fiyatı güncel liste fiyatından farklı.
- `data_loader` yükleme sonrası yetkisi: INSERT yok, TEMPORARY yok.

---

## 8. Analitik sorgular, indeksler ve yetkiler

### 8.1 Q1–Q5 (V3 migration, `rpt_q*` view'ları)

| Sorgu | Tablolar (katalogdan) | Sayı | Yapı | Rapor §8.3 ile |
|---|---|---|---|---|
| Q1 | store_order, order_item, product, publisher | 4 | CTE + aylık toplam alt sorgusu, GROUP BY, DENSE_RANK | Uyumlu |
| Q2 | store_order, order_item, product, product_genre, genre | 5 | tamamlanmış sipariş `IN` alt sorgusu, GROUP BY + HAVING ≥ 25, RANK | Uyumlu |
| Q3 | app_user, store_order, order_item | 3 | ortalama alt sorgusu (CTE), GROUP BY + HAVING | Uyumlu |
| Q4 | library_entry, base_game, product, play_session | 4 | LEFT JOIN, kullanıcı/oyun süre alt sorgusu, GROUP BY + HAVING | Uyumlu |
| Q5 | app_user, library_entry, base_game, dlc, product | 5 | EXISTS alt sorgusu, GROUP BY + HAVING ≥ 100 | Uyumlu |

Aggregate mantığı: hiçbir sorgu PAYMENT_ATTEMPT'e JOIN yapmıyor (gelir çift sayılmıyor); gelir yalnızca COMPLETED siparişlerden.
Çapraz kontrol: Q1'in Mart 2026 ay toplamı (8.389.882,44) `v_game_sales_monthly` toplamıyla aynı. Doğruluk `ReportsIT` ile elle
hesaplanmış değerlere karşı doğrulandı. Not: Q4 `now()` kullandığı için sonucu zamanla değişir (23.11: 3.835 satır, 30.11: 3.849 satır).

### 8.2 İndeks deneyleri — kayıtlı sonuçların yeniden üretimi

Aynı seed'li veri, aynı parametreler (uid = 11564, pid = 3325, pub = 7), aynı betik; izole yığında 1 ısınma + 5 koşu, ortanca (ms):

| Deney | Kayıtlı (23.11) önce → sonra | Oran | Bu denetim (30.11) önce → sonra | Oran | Plan türü |
|---|---|---|---|---|---|
| IX1 `store_order(user_id, created_at DESC)` | 14,967 → 0,065 | 230× | 18,420 → 0,072 | 256× | aynı |
| IX2 `store_order(completed_at, order_id) WHERE COMPLETED` | 21,318 → 29,186 | **0,7×** | 22,409 → 29,818 | **0,8×** | aynı |
| IX2 + `random_page_cost = 1.1` | 22,293 → 11,269 | 2,0× | 21,521 → 11,722 | 1,8× | aynı |
| IX3 `order_item(product_id, order_id)` | 14,820 → 2,962 | 5,0× | 14,952 → 2,705 | 5,5× | aynı |
| IX4 `play_session(library_id, started_at)` | 38,514 → 1,680 | 22,9× | 37,139 → 2,325 | 16,0× | indeks aynı; erişim Index Scan → Bitmap Index Scan |
| IX4 ikinci iş yükü (Q4) | 1.386 → 1.220 | 1,1× | 1.448 → 1.243 | 1,2× | aynı |
| IX5 `product(publisher_id, release_date)` | 0,575 → 0,215 | 2,7× | 0,335 → 0,182 | 1,8× | aynı |
| IX5 ikinci iş yükü (Q1) | 592 → 582 | 1,0× | 606 → 603 | 1,0× | aynı |

Q1–Q5 nihai plan süreleri: kayıtlı 576 / 439 / 703 / 1.250 / 864 ms; bu denetim 601 / 455 / 693 / 1.274 / 871 ms (±%4).
Sonuç: `docs/PERFORMANS.md` içindeki ölçümler ve yorumlar (IX2'nin varsayılan ayarlarla yavaşlaması, `random_page_cost` etkisi,
geniş sorgularda sequential scan, Q5'te JIT) yeniden üretilebilir. IX4'teki erişim yöntemi farkı `ANALYZE` örneklemesine bağlı
ölçüm değişkenliğidir; sonuç (≥16× hızlanma) değişmez.

### 8.3 GRANT / REVOKE ve roller (canlı katalog)

| Rol | super | createrole | bypassrls | login |
|---|---|---|---|---|
| db_admin | hayır | evet | hayır | evet |
| app_customer / app_admin / reporting_readonly / data_loader | hayır | hayır | hayır | evet |

PUBLIC: veritabanı CONNECT yok, şema USAGE yok, tablo yetkisi 0.

| Nesne | app_customer | app_admin | reporting_readonly | data_loader |
|---|---|---|---|---|
| app_user | S, U (sütun: display_name, password_hash) | — | — | — |
| store_order | S I U (status, completed_at) | — | — | — |
| order_item / payment_attempt / library_entry | S I | — | — | — |
| play_session / review | S I U (sütun) | — | — | — |
| wishlist | S I D | — | — | — |
| product | S | S I U | S | — |
| genre | S | S I U D | S | — |
| rpt_q1 … rpt_q5 | — | S | S | — |
| v_order_summary (security_invoker) | S | — | — | — |

RLS: 9 tabloda 17 politika (müşteri: yalnızca kendi satırları; data_loader: yalnızca yükleme sırasında etkin).
Rapor §7.2 ile uyumlu; `DbSecurityIT` 11/11 PASS.

---

## 9. Final teslim dosyaları — eksikler

Ara rapor §9.4'te finalde teslim edileceği belirtilenler:

| Teslim öğesi | Depodaki karşılığı | Durum |
|---|---|---|
| **Final rapor belgesi (DOCX/PDF)** | — | **EKSİK** |
| Tam EER ve ilişkisel şema diyagramları | `docs/SEMA.md` (Mermaid; GitHub'da çizilir). İlişkisel diyagram gerçek şemayla otomatik karşılaştırıldı: 18/18 tablo ve sütunlar, 22/22 FK aynı | **Var**: `docs/final-evidence/schema.png` (9216×4266) ve `eer.png` (8592×4620); render edilen SVG'de 18 varlık / 22 ilişki, EER'de 18 tablo ve 22 FK eşlemesi doğrulandı |
| Normalizasyon kanıtları | `docs/NORMALIZASYON.md` | Var |
| Çalıştırılabilir DDL / trigger / view / indeks / yetki betikleri | `backend/src/main/resources/db/migration/V1–V6` | Var |
| Veri üretim / yükleme kodu | `datagen/` | Var |
| Uygulama kaynak kodu | `backend/`, `frontend/` | Var |
| Kurulum yönergesi | `README.md` | Var |
| Kullanım örnekleri | `docs/kanit/ekran/` (16 ekran), `README.md` | **KISMİ**: UC01–UC03'ü adım adım anlatan metin yok (final raporda olmalı) |
| EXPLAIN karşılaştırmaları | `docs/PERFORMANS.md`, `perf/results/` | Var |
| Q1–Q5 SQL'lerinin ayrı dosyaları | SQL yalnızca V3 migration içinde | **KISMİ** (isteğe bağlı; raporda migration'dan alıntı yeterli olabilir) |
| Ekip katkısı / eşit katkı (ara rapor §9.1) ve geliştirme ortamı sürümleri (§6) | README'de sürümler var; katkı tablosu yok | **EKSİK** (final rapor içeriği) |
| Dersin resmi proje rehberi ([1]) | Depoda yok | **BLOCKED**: rehberdeki özel teslim kuralları denetlenemedi |

---

## 10. Bulgular — önem sırasına göre

| # | Önem | Bulgu | Kanıt | Önerilen düzeltme |
|---|---|---|---|---|
| B1 | ~~YÜKSEK~~ **KAPATILDI** (güvenlik) | Herkese açık varsayılan `JWT_SECRET` ile sahte ADMIN/müşteri token'ı kabul ediliyordu. | İlk denetim: sahte ADMIN token → 200. Düzeltme sonrası: 401 (canlı ve izole yığın, §12) | Uygulandı: `JwtSecretPolicy` (fail-fast), varsayılanlar kaldırıldı, `scripts/setup-env.sh`, negatif testler. **Commit edilmesi gerekiyor.** |
| B2 | **YÜKSEK** (teslim) | Final rapor belgesi yok. | §9 | Mevcut `docs/` içeriğinden derlenmeli: izlenebilirlik, tasarım notları (Ç1–Ç16), şema, normalizasyon, test sonuçları, performans, ekran görüntüleri, ekip katkısı. |
| B3 | ~~ORTA~~ **KAPATILDI** (teslim) | EER / ilişkisel şema yalnızca Mermaid metniydi. | §9, §12.4 | `docs/final-evidence/schema.png` ve `eer.png` üretildi ve şemayla doğrulandı. |
| B4 | ORTA (test) | Otomatik tarayıcı E2E testi yok; CI yok. | §5.3 | Demo öncesi `scripts/screenshots.mjs` + elle kontrol; isteğe bağlı Playwright ve GitHub Actions. |
| B5 | DÜŞÜK (güvenlik) | Seed admin, sentetik kullanıcılar ve DB rolleri için demo parolaları herkese açık depoda; `/api/health` herkese açık şekilde DB rol adlarını ve sunucu sürümünü gösteriyor. | README, compose, health yanıtı | Demo için kabul edilebilir; raporda "yalnızca geliştirme" olarak belirtilmeli. Gerekirse health ayrıntısını kısalt. |
| B6 | DÜŞÜK (performans) | Varsayılan `random_page_cost = 4` IX2 planını kötüleştiriyor; Q5'te JIT süreyi neredeyse ikiye katlıyor. | §8.2; `docs/PERFORMANS.md` | Ölçümlerle belgelenmiş. İsterseniz compose'a `-c random_page_cost=1.1 -c jit=off` eklenebilir (ölçümler yeniden alınmalı). |
| B7 | DÜŞÜK (rapor tutarlılığı) | Q4 `now()`'a bağlı olduğundan sonuçlar zamanla değişiyor (3.835 → 3.849). Canlı veri sentetik veriden 4 sipariş fazla. | §7.1, §8.1 | Raporda ölçüm tarihini belirtin; isterseniz teslim öncesi temiz yükleme yapın (bu, kullanıcı kararıdır; volume silmeyi gerektirir). |
| B8 | BİLGİ | IX4'te iki koşu arasında erişim yöntemi farkı (Index Scan ↔ Bitmap Index Scan). | §8.2 | `docs/PERFORMANS.md`'ye ölçüm değişkenliği notu eklenebilir. |
| B9 | BİLGİ | `scripts/test_report.py` başlık satırı, okunan dizinden bağımsız olarak "Kaynak XML: docs/kanit/surefire/" yazıyor. | çıktı | Kozmetik; başlıkta gerçek dizin kullanılmalı. |

İstenen fonksiyonel senaryoların hiçbirinde FAIL yoktur. İlk denetimdeki tek FAIL olan B1, güncellemede giderilmiş ve PASS olmuştur.

---

## 11. Yeniden çalıştırma komutları

```bash
# Uygulama (veri korunur). İlk kurulumda veya .env yoksa önce:
scripts/setup-env.sh            # JWT_SECRET'ı güvenli rastgele üretir (değer gösterilmez)
docker compose up -d --build
python3 scripts/jwt_security_check.py --base http://127.0.0.1:8080   # JWT güvenlik regresyonu
curl http://127.0.0.1:8080/api/health

# Backend entegrasyon testleri (izole, Testcontainers)
scripts/mvn.sh test
python3 scripts/test_report.py backend/target/surefire-reports      # test başına tablo

# Frontend testleri ve derleme (temiz konteyner)
docker run --rm -v "$PWD/frontend":/src:ro node:22-alpine sh -c \
  "cp -r /src /app && cd /app && npm ci && npm test && npm run build"

# Canlı veride salt okunur tutarlılık denetimi
docker compose exec -T -e PGOPTIONS="-c default_transaction_read_only=on" db \
  psql -X -U postgres -d oyunport < datagen/sql/30_validate.sql

# Yazan senaryolar ve indeks deneyleri için izole kopya (canlı veriye dokunmaz)
export COMPOSE_PROJECT_NAME=oyunport-audit WEB_HOST_PORT=18080 BACKEND_HOST_PORT=18081 DB_HOST_PORT=55443
docker compose up -d --build
datagen/load.sh                 # DİKKAT: docs/kanit/veri_*.txt dosyalarının üzerine yazar
python3 scripts/e2e_smoke.py --base http://127.0.0.1:18080
perf/run_index_experiments.sh   # DİKKAT: perf/results/ üzerine yazar
unset COMPOSE_PROJECT_NAME WEB_HOST_PORT BACKEND_HOST_PORT DB_HOST_PORT
```

Bu denetimde son iki betik, depo dosyalarının üzerine yazmamak için çıktı yolları scratchpad'e yönlendirilmiş kopyalarla çalıştırıldı.

**Güncel durum (30.11.2026, düzeltme sonrası):** Canlı yığın (`oyunport`) çalışıyor; proje kökünde `.env` (Git dışında,
izin 600) yalnızca yeni `JWT_SECRET`'ı içeriyor; backend bu anahtarla yeniden başlatıldı, veritabanı konteyneri ve verisi
değişmedi. İzole yığın (`oyunport-audit`) testlerden sonra durduruldu; volume'u `oyunport-audit_pgdata` (≈2,0 GB) silinmedi.
Artık gerekmiyorsa kaldırma kararı size aittir: `docker compose -p oyunport-audit down -v` (yalnızca denetim kopyası).

---

## 12. Güncelleme — JWT güvenlik düzeltmesi (B1) ve doğrulama

### 12.1 Yapılan değişiklik

- `JwtSecretPolicy` (yeni): `JWT_SECRET` tanımsız, boş, 32 bayttan kısa, yer tutucu (ör. `CHANGE_ME`, `<…>`, `${…}`),
  depoda daha önce yayımlanmış eski varsayılan değer veya açıkça rastgele olmayan bir dizi ise **backend başlamaz**.
  Hata mesajı değeri içermez.
- `application.yml` ve `docker-compose.yml`: `JWT_SECRET` varsayılanı kaldırıldı.
- `.env.example`: yalnızca açıklayıcı yer tutucular. `scripts/setup-env.sh` (yeni): `.env`'yi oluşturur, `JWT_SECRET`'ı
  48 rastgele bayttan (64 karakter base64url) üretir, değeri göstermez, izni 600 yapar; `--rotate-jwt` ile yeniler;
  `--db-passwords` yalnızca boş volume'da çalışır (mevcut rollerin parolası değiştirilmez).
- `scripts/jwt_security_check.py` (yeni): eski anahtarla sahte ADMIN/müşteri token'ı, `alg=none`, eski meşru token ve yeni giriş kontrolleri.
- Testler: `JwtSecretPolicyTest` (8), `JwtStartupTest` (4); entegrasyon testleri her koşuda rastgele anahtar kullanır.
- README: kurulum adımı ve JWT bölümü (anahtar değişince eski token'ların geçersiz olacağı belirtildi).
- Mevcut kullanıcı parolaları, DB rol parolaları ve veritabanı **değiştirilmedi**.

### 12.2 Güvenlik test sonuçları

| # | Test | Yöntem | Sonuç |
|---|---|---|---|
| 1 | JWT_SECRET yoksa başlamaz | `JwtStartupTest` + izole yığında backend konteyneri | **PASS** — çıkış kodu 1, `JWT_SECRET geçersiz: tanımlı değil veya boş.` |
| 2 | Varsayılan secret ile başlamaz | aynı (eski varsayılan ve `.env.example` yer tutucusu) | **PASS** — çıkış kodu 1, ilgili gerekçe; loglarda değer yok |
| 3 | Güçlü secret ile başlar | aynı, `setup-env.sh` ile üretilen değer | **PASS** — healthy, `/api/health` 200 |
| 4 | Eski secret ile sahte ADMIN token reddedilir | `jwt_security_check.py` (canlı + izole) | **PASS** — 401 (düzeltme öncesi 200) |
| 5 | Eski secret ile müşteri impersonation başarısız | aynı (`/api/orders`, `/api/library`, `/api/me`) | **PASS** — 401 (düzeltme öncesi 200) |
| 6 | Yeni secret ile giriş ve yetkili işlemler | aynı `--login` (müşteri + admin), e2e | **PASS** — 200; düzeltme öncesi verilmiş meşru token 401 |
| 7 | Regresyon | `scripts/mvn.sh test`; frontend `npm test`/build; `e2e_smoke.py`; ek senaryolar | **PASS** — 86/86, 33/33, 22/22, 18/18 |

### 12.3 Veri korunumu

Düzeltme ve backend yeniden başlatması sonrası canlı veritabanında 18 tablonun satır sayıları ilk denetimle **aynı**
(store_order 300.004) ve 17 tutarlılık denetimi **17/17 OK** (salt okuma).

### 12.4 Şema görüntüleri

`docs/final-evidence/schema.png` ve `eer.png`, `docs/SEMA.md` içindeki Mermaid kaynaklarından mermaid 11.4.1 ile (npm
registry SHA-512 doğrulamalı, HTML'e gömülü) ve varsayılan sandbox'ı açık headless Chrome ile üretildi; Chrome güvenlik
bayrakları değiştirilmedi. Doğrulama: `docs/final-evidence/raw/diagram_render_verification.txt` (SONUÇ: PASS).

### 12.5 Açık kalan

- Final rapor belgesi (ayrıca hazırlanacak).
- Kanıt paketi: `docs/final-evidence/` ve `BIL372_final_evidence.zip` (bkz. `docs/final-evidence/evidence-manifest.md`).
