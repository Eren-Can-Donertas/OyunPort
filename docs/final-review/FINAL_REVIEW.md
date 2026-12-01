# OyunPort — Son Teslim Öncesi Bağımsız Denetim (Final PDF ↔ Gerçek Sistem)

- **Denetim tarihi:** 1 Aralık 2026 · **Final teslim:** 3 Aralık 2026, 23:59
- **Denetlenen rapor:** `BIL372_OyunPort_Final_Rapor_Yusuf_Eren.pdf` (22 sayfa, SHA-256 `6eea83cf95efa139…`).
  Belirtilen yol `docs/final-review/…` mevcut değildi; aynı dosya depo kökünde (izlenmeyen) ve `docs/BIL372_OyunPort_Final_Rapor.pdf`
  olarak (commit `45ea07a`) bulundu — ikisi bayt bayt aynı.
- **Denetlenen kod:** `main` @ `45ea07a` (= `origin/main`). `3bda16c` sonrası tek commit `45ea07a` yalnızca belge/diyagram/demo
  SQL'i değiştirir; **backend, frontend, migration ve compose değişmemiştir.**
- **Yöntem:** PDF'nin 22 sayfası metin olarak tamamen, 1, 5, 7, 8, 13, 16–19, 21–22. sayfalar görsel olarak incelendi. Her teknik iddia
  migration/Java/test/kanıt dosyası veya canlı katalog sorgusuyla karşılaştırıldı. Canlı veritabanında yalnızca salt okunur
  (`default_transaction_read_only=on`) sorgular; yazan testler Testcontainers veya izole `oyunport-audit` yığınında çalıştırıldı.
  Hiçbir dosya düzeltilmedi; commit/push yapılmadı. Rapora gizli değer yazılmadı.

---

## 1. Genel PASS / FAIL / BLOCKED tablosu

| Alan | Durum | Not |
|---|---|---|
| A1 Git durumu (`HEAD = origin/main = 45ea07a`, ağaç temiz) | **PASS** | Yalnızca kökteki rapor PDF kopyası izlenmiyor |
| A3 `3bda16c` sonrası değişiklik | **PASS (bilgi)** | `45ea07a`: yalnızca docs/diagram/demo SQL; kod aynı |
| A4 React / Spring Boot / PostgreSQL sağlığı | **PASS** | nginx SPA, `/api/health` 200 (web ve backend), Flyway 6 migration "up to date", pg_isready |
| A5 JWT_SECRET düzeltmesi korunuyor | **PASS** | `JwtSecretPolicy` + `JwtService` çağrısı; config'lerde varsayılan yok; `.env` 600, Git dışı |
| B Şema sayıları (18/22/22/18/12/41) | **PASS** | Canlı katalogla birebir |
| B Flyway V1–V6 | **PASS** | `1,2,3,4,5,6`, hepsi başarılı |
| B EER total+disjoint, weak entity | **PASS** | Şekil 1 doğru; diyagram okunabilirliği düşük (DÜŞÜK) |
| B FK ON DELETE/UPDATE | **PASS** | 5 CASCADE / 17 RESTRICT; 22/22 ON UPDATE RESTRICT |
| B 5 rol / 17 RLS politikası | **PASS** | 8 müşteri + 9 data_loader; hiçbiri süper kullanıcı değil |
| B T1/T2, DLC, çift satın alma, idempotency | **PASS** | Testler + izole E2E |
| B Q1–Q5 kodla birebir | **FAIL (biçimsel)** | Mantık aynı, PDF'deki SQL'ler sadeleştirilmiş/yeniden adlandırılmış |
| B 300.004 sipariş ve 30.11 sayıları | **PASS** | Bugün de aynı |
| B EXPLAIN maliyetleri / süreler | **PASS (not ile)** | Değerler ham dosyalarla eşleşiyor; maliyet sütunu 23.11 ölçümünden |
| B IX2 0,75× ve IX2* | **PASS** | CSV ile birebir; bugün izole kopyada yön tekrar doğrulandı |
| B **BCNF iddiası (18/18)** | **FAIL** | `LIBRARY_ENTRY` ve `PAYMENT_ATTEMPT` için savunulamaz (§3, O1) |
| B Ekip katkısı, teknolojiler, yapı | **PASS / soru** | Sürümler doğru; katkı tablosu ara rapor planının birebir kopyası (Soru 1) |
| C PDF görsel kalite | **FAIL (kısmi)** | s.18 ve s.21 ekran görüntüleri sayfa boyutunda okunamıyor; s.17 grafik başlıkları çakışıyor |
| C Gizli bilgi | **PASS** | Şifre, token, JWT değeri, e-posta yok |
| C Abartılı iddia | **FAIL (küçük)** | E2E satırında "rollback"; "18 tablonun tamamı BCNF" |
| D Testler (86 / 33 / 22 / 18 / 17 / JWT) | **PASS** | §2 |
| E Resmî proje yönergesi | **BLOCKED** | Depoda ve kontrol edilen klasörlerde yok |
| E Teslim paketi | **PASS (eksiklerle)** | Kanıt manifesti ve ZIP güncel değil (§6) |

---

## 2. Gerçek test sonuçları (1 Aralık 2026)

| Paket | Komut / yöntem | Ortam | Sonuç |
|---|---|---|---|
| Backend | `scripts/mvn.sh test` | Testcontainers PostgreSQL 16 (izole) | **86/86 PASS** (0 hata, 0 atlandı; 43,0 s) |
| Frontend | `npm ci && npm test && npm run build` (temiz `node:22-alpine`, kaynak salt okunur) | izole | **33/33 PASS**; `tsc` + `vite build` hatasız; paket `index-Ulpx63uR.js` (sunulanla aynı) |
| Smoke | `python3 scripts/e2e_smoke.py --base http://127.0.0.1:18080` | izole `oyunport-audit` | **22/22 PASS** |
| Ek E2E | denetim betiği (30.11 ile aynı 18 senaryo) | izole `oyunport-audit` | **18/18 PASS** (paralel ödeme `[200, 409]`, tek sahiplik) |
| İş kuralı SQL | `datagen/sql/30_validate.sql` | canlı, salt okunur | **17/17 OK** (0 ihlal) |
| JWT güvenlik | `python3 scripts/jwt_security_check.py` | canlı (yalnızca giriş + GET) | giriş yok **6/6**, müşteri **8/8**, admin **9/9** PASS |
| Ek: DEVELOPER katılım kuralı | elle SQL (COMMIT anında reddedilmeli) | izole | **PASS** — geliştiricisiz ürün ve son geliştiriciyi silme `[EER] … DEVELOPER` ile reddedildi |
| Ek: indeks deneyi tekrarı | `perf/run_index_experiments.sh` kopyası (çıktı scratchpad'e) | izole | yön ve plan türü aynı (IX2 0,66× yavaş; IX2* 1,48×; IX1 127×) — mutlak süreler sistem yükü (load ≈ 3, iki yığın) nedeniyle 30.11'den yüksek; rapordaki sayıların yerine kullanılmamalı |

**JWT 9/9 – 8/8 farkı:** Betikteki kontrol sayısı seçeneklere bağlıdır: 6 sahte-token kontrolü her zaman; `--old-token-file`
+1; `--login` +2 (giriş + yetkili işlem); hesap ADMIN ise +1. Dolayısıyla müşteri girişi **8**, admin girişi **9**, 30.11'deki
"müşteri + eski meşru token" koşusu **9** kontrol üretir. Her iki sayı da doğrudur; hiçbirinde FAIL yoktur. Eski meşru token
anahtar değiştiği için bugün yeniden üretilemez (o kontrol 30.11 ham kanıtında: `docs/final-evidence/raw/jwt_check_after_fix_*`).

---

## 3. Kod – PDF uyuşmazlıkları (tam liste)

| # | Sayfa | PDF'deki ifade | Gerçek durum (kanıt) |
|---|---|---|---|
| U1 | 7, 21 | "18 tablonun tamamı BCNF'dedir"; Tablo 4.2'de `LIBRARY_ENTRY` ve `PAYMENT_ATTEMPT` BCNF | **LIBRARY_ENTRY:** `order_id → user_id` bağımlılığı tabloda geçerli ve `library_entry_source` trigger'ıyla zorlanıyor (canlıda 0 ihlal; 431.408 satır aynı `order_id`'yi paylaşıyor) — `order_id` süper anahtar değil ⇒ BCNF değil (user_id asal olduğundan bu FD 3NF'yi bozmaz). Ayrıca `acquired_at` 539.420/539.420 kayıtta `store_order.completed_at`'e eşit; bu bir kural sayılırsa `order_id → acquired_at` aday anahtar `(order_id, line_no)`'ya kısmi bağımlılıktır (2NF ihlali). **PAYMENT_ATTEMPT:** `amount`, trigger ile sipariş kalem toplamına eşitlenir; 53.943 çok denemeli siparişte 0 farklı tutar ⇒ `payment_id → order_id → amount` geçişli bağımlılık (3NF/BCNF ihlali). Not: aynı hata depodaki `docs/NORMALIZASYON.md` dosyasında da var. |
| U2 | 14–15 | Q1–Q5 SQL'leri kod olarak verilmiş | `V3__views_and_analytics.sql` ile mantık aynı (eşikler, 30 gün, saat dilimi, `is_active`, JOIN'ler), fakat **birebir değil**: Q1'de `revenue_rank`→`rnk`, `publisher_id`/`month_revenue` çıktıdan çıkarılmış; Q2 CTE yapısı değişmiş; Q3'te `email` ve `avg_customer_spend` yok; Q4'te `avg_hours_played` yok; Q5'te `dlc_count` yok. |
| U3 | 21 | "Uçtan Uca Smoke + Ek Senaryolar … rollback" | ROLLBACK yalnızca backend entegrasyon testinde (`CheckoutIT.rollbackLeavesNoPartialRecords`, test kancasıyla) doğrulanır; smoke/ek E2E'de rollback senaryosu yoktur. |
| U4 | 9 | "V5 … (5 rol, …)" | V5 dört rol oluşturur (`app_customer`, `app_admin`, `reporting_readonly`, `data_loader`); `db_admin` `db/init/01-create-db-admin.sh` ile oluşturulur. |
| U5 | 13 | "≈ 3,1 milyon satırlık 18 CSV dosyası" | Üretici **17** CSV yazar (`user_role` CSV değil, SQL ile doldurulur). |
| U6 | 16 | "Aşağıdaki tablo 30 Kasım 2026 yeniden üretim sürelerini, plan maliyeti … birlikte özetler" | Süre ve shared hit sütunları 30.11 (CSV ile birebir); **maliyet sütunu 23.11 ölçümünden** (`perf/results/ozet.json`). |
| U7 | 10 | `dlc` DDL kesiti | V1'deki iki FK'de `ON UPDATE RESTRICT` ve BR05 yorum satırı kısaltılmış; "temsilî" denmiş ama "kısaltılmış" belirtilmemiş. |
| U8 | 6 | "V1 … ile canlı veritabanı arasında 18/18 tablo ve 22/22 FK eşleşmesi otomatik testlerle doğrulanmıştır" | Otomatik testler (SchemaConstraintsIT) migration'lardan kurulan **test** veritabanında çalışır; canlı veritabanı karşılaştırması salt okunur katalog sorgusuyla yapıldı (`raw/diagram_render_verification.txt`). |
| U9 | 9 | Şekil 3: "HTTPS/HTTP REST" | Yapılandırmada TLS yok; yalnızca HTTP (127.0.0.1). |
| U10 | 1 | "Doğrulanan Sürüm: main @ 3bda16c" | Kod `45ea07a` ile aynı; rapor ve diyagramlar `45ea07a`'da. Yanlış değil, ancak teslim sürümü `45ea07a`. |
| U11 | 21 | "17/17 OK · 9/9 PASS" | Doğru; hangi koşu olduğu belirtilmeli (admin veya müşteri + eski token: 9; müşteri: 8). |
| U12 | 3–4 | DEVELOPS/CLASSIFIED_AS "PRODUCT total (≥ 1)" | Doğru ve zorlanıyor, fakat zorlayan mekanizma PDF'de hiç adlandırılmamış (aşağıdaki "Katılım kuralı" kutusu). |
| U13 | 22 | `perf/run_index_experiments.sh  # İndeksli/indekssiz EXPLAIN × 5` | Betik indeksleri geçici olarak DROP eder; "yalnızca izole/test ortamında" uyarısı yok (README'deki `demo_index_effect.sql` komutu da canlı projeyi hedefliyor). |
| U14 | 14 | Q tablosundaki süreler | 30.11 **tek** EXPLAIN koşusu (indeks tablosundaki 5 koşu ortancasından farklı yöntem); belirtilmemiş. |

**Katılım kuralı (≥ 1 DEVELOPER ve ≥ 1 GENRE) gerçekte nerede zorlanıyor:**
1. **Veritabanı:** `V2__integrity_triggers.sql` — `product_classification` (AFTER INSERT ON product), `product_genre_minimum`,
   `product_developer_minimum` (AFTER DELETE OR UPDATE); üçü `DEFERRABLE INITIALLY DEFERRED`, commit anında `trg_product_classification`.
2. **Servis:** `AdminCatalogService.validate` (satır 150–151) boş tür/geliştirici listesini 400 ile reddeder.
3. **Test:** `SchemaConstraintsIT.productNeedsGenreAndDeveloper` yalnızca **GENRE** yolunu test eder (görünen adı "GENRE veya DEVELOPER"
   demesine rağmen); `AdminIT` türsüz ürünü sınar. **DEVELOPER yolu için otomatik test yok** — bu denetimde izole veritabanında elle
   doğrulandı (iki durumda da COMMIT `[EER] … DEVELOPER` ile reddedildi).
4. **Veri:** canlı veritabanında 0 ihlal.

**Doğrulanan ve uyuşan başlıca iddialar** (değişiklik gerekmez): s.1–2 özet sayıları; s.3 BR01–BR09 mekanizmaları; s.4 kardinalite/katılım
tablosu; s.5 EER içeriği (13 varlık, 14 ilişki, weak entity, tanımlayıcı ilişki, total+disjoint, türetilmiş öznitelik); s.6 tablo grupları ve
2NF sayımları (11 + 7); s.8 şema (18 tablo, 22 ok, 5 turuncu CASCADE; `schema.py` gerçekten V1'i ayrıştırıyor); s.9 sürümler ve havuz
boyutları (20/5); s.10–11 FK tablosu ve yetki matrisi; s.12 GRANT ve `v_order_summary` kesitleri (V5/V3 ile aynı); s.13 satır sayıları ve
≈ 3,13 M toplam; s.15–16 Q1–Q5 kök maliyetleri, shared hit, external merge 38 MB, Memoize, Q5 hashed subplan (`SubPlan 3`, `loops=1`,
88.592 satır), JIT 831,6/442,9 ms; s.16 indeks tablosunun süreleri/oranları; s.17 IX1 plan kesitleri (23.11 ham dosya, koşu 1); s.18 "16 DLC"
(ürün 3841'in 16 DLC'si var).

---

## 4. Düzeltmeler (öncelik sırasıyla)

**Kritik:** Teslimi engelleyen teknik hata bulunmadı. Uygulama, veritabanı, veri ve testler beklendiği gibi çalışıyor.

**Orta (teslimden önce düzeltilmesi önerilir):**

| # | Düzeltme | Neden |
|---|---|---|
| O1 | Normalizasyon bölümünü (s.7, s.21) düzelt: `LIBRARY_ENTRY` ve `PAYMENT_ATTEMPT`'i "bilinçli denormalizasyon" olarak açıkla | Veritabanı dersi için en kolay fark edilecek akademik hata; veriyle kanıtlanabilir (U1) |
| O2 | s.18 ve s.21 ekran görüntülerini kırp (üst kısım) ve tam sayfa genişliğinde yerleştir; veya tek sütuna al | Sayfa boyutunda yazılar okunamıyor (s.19–20 örnek alınabilir) |
| O3 | s.14–15 SQL kutularına "sadeleştirilmiş; tam tanım `V3__views_and_analytics.sql`" notu ekle veya V3'ten birebir kopyala | "Kod" olarak sunulan metin dosyayla birebir değil (U2) |
| O4 | s.21 E2E satırından "rollback"ı çıkar; backend satırına ekle | Abartılı iddia (U3) |
| O5 | Kanıt seti tutarlılığı: `docs/final-evidence/evidence-manifest.md` ve `raw/diagram_render_verification.txt` hâlâ eski Mermaid PNG'lerini (9216×4266, eski SHA) anlatıyor; `eer.png/schema.png` artık Graphviz çıktısı (7332×3728 / 5576×3096); `eer.svg`, `schema.svg`, `docs/diagrams/` manifestte yok. `BIL372_final_evidence.zip` 30.11'de oluşturuldu ve eski PNG'leri içeriyor | Teslim kanıtı ile depo çelişiyor |

**Düşük:**

| # | Düzeltme |
|---|---|
| D1 | s.9 "V5 … (5 rol" → "4 uygulama rolü; `db_admin` önyükleme betiğinde" (U4) |
| D2 | s.13 "18 CSV" → "17 CSV" (U5) |
| D3 | s.16 tablo başlığı/metni: "maliyet sütunu 23.11 ölçümü" (U6) |
| D4 | s.17 Şekil 5: iki grafik başlığı çakışıyor; açıklama kutusu IX2 çubuklarını örtüyor |
| D5 | s.10 DDL: "kısaltılmış kesit" ifadesi veya `ON UPDATE RESTRICT`'i ekle (U7) |
| D6 | s.6 "otomatik testlerle" ifadesini U8'e göre düzelt |
| D7 | s.9 Şekil 3 "HTTPS/HTTP" → "HTTP" (U9) |
| D8 | s.1 sürüm: "Kod sürümü 3bda16c; teslim commit'i 45ea07a" (U10) |
| D9 | s.21 "9/9" yanına koşu türünü ekle (U11) |
| D10 | s.3/s.4: ≥ 1 tür/geliştirici kuralının `product_classification` deferred trigger'ıyla zorlandığını yaz (U12) |
| D11 | s.22 ve README: `perf/run_index_experiments.sh` ve `demo_index_effect.sql` için "yalnızca izole/test ortamında" uyarısı (U13) |
| D12 | s.14 Q tablosu: "tek koşu (30.11, canlı)" notu (U14) |
| D13 | s.13 grafikteki "STORE_ORDER*" yıldızının açıklaması yok |
| D14 | s.5 ve s.8 diyagramları sayfanın ≈ %60'ını kullanıyor; yazılar baskıda ≈ 5–6 pt (vektör olduğu için ekranda yakınlaştırılabilir). Mümkünse büyüt |
| D15 | s.1 içindekiler: sayfa numarası yok; 4. başlık metni gövdedeki başlıkla farklı |
| D16 | s.22 kaynaklar: ara raporda olan dersin proje rehberi kaynağı finalde yok |
| D17 | Test boşluğu: `SchemaConstraintsIT.productNeedsGenreAndDeveloper` DEVELOPER yolunu da test etmeli (kural çalışıyor, yalnızca otomatik test eksik) |
| D18 | `docs/NORMALIZASYON.md` (depo belgesi) U1 ile aynı hatayı içeriyor |

---

## 5. PDF'de değişmesi gereken sayfa ve ifadeler (önerilen metin)

**Sayfa 7 — BCNF paragrafının son cümlesi**
- Mevcut: "Sonuç olarak 18 tablonun tamamı BCNF'dedir ve ayrıştırma gerektiren bir ilişki kalmamıştır."
- Önerilen: "16 tablo BCNF'dedir. LIBRARY_ENTRY ve PAYMENT_ATTEMPT'te bilinçli, trigger ile tutarlılığı korunan iki fazlalık vardır:
  LIBRARY_ENTRY'de `order_id → user_id` (ve `acquired_at = completed_at`), PAYMENT_ATTEMPT'te `order_id → amount`
  (`amount = Σ unit_price_paid`). İlki BR02'nin `UNIQUE(user_id, product_id)` ile bildirimsel olarak zorlanabilmesi, ikincisi her ödeme
  denemesinin tahsil edilmek istenen tutarının denetim izi olarak saklanması için tutulmuştur; ayrıştırma bu kısıtların bildirimsel
  zorlanmasını kaybettirir."

**Sayfa 7 — Tablo 4.2**
- `LIBRARY_ENTRY` satırı "En Yüksek NF": BCNF → **3NF**, FD'lere `order_id → user_id` eklenmeli. Bu sınıflandırma ancak
  `acquired_at` sipariş tamamlanma anından **bağımsız** bir olgu olarak tanımlanırsa geçerlidir (şemada zorlanmıyor; uygulama ve veri
  her zaman `acquired_at = completed_at` yazıyor). "Edinim anı = tamamlanma anı" bir kural kabul edilirse `order_id → acquired_at`,
  aday anahtar `(order_id, line_no)`'nun bir parçasına kısmi bağımlılıktır ve tablo 2NF'yi de sağlamaz; o durumda "bilinçli
  denormalizasyon" ifadesi kullanılmalıdır.
- `PAYMENT_ATTEMPT` satırı: BCNF → **2NF (bilinçli)**, FD'lere `order_id → amount` eklenmeli.
  (Alternatif: `amount`'ı kavramsal olarak denemeye özgü sayıp "yalnızca kapsam gereği sipariş toplamına eşit" diye savunmak — bkz. Soru 2.)
- "İlişkiler arası fazlalık notu" kutusundaki "tablo içi BCNF'yi ihlal etmez" ifadesi kaldırılmalı.

**Sayfa 21 — 7. Sonuç, ilk paragrafın son cümlesi**
- Mevcut: "… ve 18 tablonun tamamının BCNF'de olduğu gösterilmiştir."
- Önerilen: "… 16 tablonun BCNF'de olduğu, iki tablodaki bilinçli fazlalığın ise trigger'larla tutarlı tutulduğu gösterilmiştir."

**Sayfa 21 — 6.3 tablosu**
- "Uçtan Uca Smoke + Ek Senaryolar … DLC, paralel ödeme, **rollback**, 401/403/404" → "… DLC, paralel ödeme, 401/403/404".
- Backend satırına "ROLLBACK (test kancası)" eklenebilir.
- "17/17 OK · 9/9 PASS" → "17/17 OK · JWT 9/9 PASS (admin girişi; müşteri girişi 8/8)".

**Sayfa 14–15 — SQL kutuları**
- Her kutunun başına: "-- Sadeleştirilmiş gösterim; tam tanım: V3__views_and_analytics.sql (rpt_qN_…)". Veya V3'ten birebir alıntı.

**Sayfa 9**
- "V5__db_roles_privileges_rls.sql (5 rol, …)" → "(4 uygulama rolü — `db_admin` önyükleme betiğinde oluşturulur —, …)".
- Şekil 3: "HTTPS/HTTP REST (/api)" → "HTTP REST (/api)".

**Sayfa 13**
- "≈ 3,1 milyon satırlık 18 CSV dosyası" → "≈ 3,1 milyon satırlık 17 CSV dosyası".

**Sayfa 16**
- "… 30 Kasım 2026 yeniden üretim sürelerini, plan maliyeti (cost) değişimlerini …" → "… 30 Kasım 2026 yeniden üretim sürelerini
  ve shared hit değerlerini; maliyet (cost) sütunu 23 Kasım ölçümünden (aynı veri ve parametreler) alınmıştır …".

**Sayfa 6**
- "… eşleşmesi otomatik testlerle doğrulanmıştır." → "… migration'lardan kurulan test veritabanında otomatik testlerle, canlı
  veritabanında ise salt okunur katalog sorgusuyla doğrulanmıştır."

**Sayfa 10**
- "temsilî DDL kesiti" → "temsilî (kısaltılmış) DDL kesiti" veya `dlc` FK'lerine `ON UPDATE RESTRICT` eklenmesi.

**Sayfa 4 (veya 3)**
- DEVELOPS/CLASSIFIED_AS satırlarının "Mantıksal Karşılık" sütununa: "+ `product_classification` deferred constraint trigger (V2)".

**Sayfa 1**
- "Doğrulanan Sürüm: main @ 3bda16c" → "Kod: main @ 3bda16c · Teslim commit'i: 45ea07a (yalnızca belge/diyagram)".

**Sayfa 17, 18, 21 (görsel)** — Şekil 5 başlık/legend çakışmasını düzelt; Şekil 6, 7, 12, 13'ü kırpılmış ve tam genişlikte yerleştir.

**Sayfa 22** — Yeniden üretim kutusunda `perf/run_index_experiments.sh` satırına "# yalnızca izole/test DB (indeksleri geçici kaldırır)".

---

## 6. Teslim paketinde eksik veya güncel olmayan dosyalar

| Öğe | Durum |
|---|---|
| Final PDF | Var (`docs/BIL372_OyunPort_Final_Rapor.pdf`); §5 düzeltmeleri bekliyor. **Downloads'ta 30.11 tarihli farklı, 21 sayfalık eski bir PDF ve DOCX var** — yanlış sürüm yükleme riski |
| Tam kaynak kod | Var (backend, frontend, datagen, perf, scripts) |
| SQL migration'ları | Var (V1–V6) |
| EER ve ilişkisel şema | Var (PDF Şekil 1–2; `docs/final-evidence/eer.*`, `schema.*`; `docs/SEMA.md` Mermaid şeması canlı DB ile birebir) |
| Normalizasyon | Var, ancak U1 düzeltmesi gerekli (PDF ve `docs/NORMALIZASYON.md`) |
| Test kanıtları | Var (`docs/final-evidence/`, `docs/kanit/`) |
| Sentetik veri betikleri | Var (`datagen/`) |
| Kurulum README | Var (JWT kurulum adımı dahil) |
| Çalıştırılabilir demo | Var; bugün belgelenen komutla ayağa kalktı, tüm katmanlar sağlıklı |
| Ekip katkı bilgisi | PDF s.22'de var; içerik ara rapor planının birebir kopyası (Soru 1) |
| `docs/final-evidence/evidence-manifest.md` | **Güncel değil** (PNG açıklamaları, boyutları, SHA'ları; SVG'ler ve `docs/diagrams/` yok) |
| `docs/final-evidence/raw/diagram_render_verification.txt` | **Güncel değil** (Mermaid render'ını anlatıyor) |
| `BIL372_final_evidence.zip` | **Güncel değil** (30.11; eski PNG'ler; final PDF yok) |
| Resmî proje yönergesi | **BLOCKED** — depoda ve kontrol edilen klasörlerde bulunamadı; teslim formatı gereksinimleri doğrulanamadı |

---

## 7. Son karar

**GO WITH MINOR FIXES**

Sistem tarafı teslime hazırdır: kod `3bda16c`'den beri değişmemiş, bütün testler bugün yeniden geçmiş (86/86, 33/33, 22/22, 18/18,
17/17, JWT 6–9/9), canlı veri 30.11 ile aynı, şema sayıları ve güvenlik düzeltmesi doğrulanmıştır. Düzeltilmesi gerekenler yalnızca
**belge** düzeyindedir; en önemlisi BCNF iddiası (O1), ardından okunamayan ekran görüntüleri (O2), SQL kutularının "sadeleştirilmiş"
olarak belirtilmesi (O3), E2E satırındaki "rollback" (O4) ve kanıt manifesti/ZIP güncellemesi (O5). Hiçbiri kod veya veritabanı
değişikliği gerektirmez.

---

## 8. Sizden gereken kararlar (en fazla beş soru)

1. **Ekip katkı tablosu (s.22)** ara raporun §9.1 planıyla kelimesi kelimesine aynı. Gerçek katkı dağılımını yansıtıyor mu? Ayrıca ders
   yönergesi yapay zekâ/araç kullanımının beyan edilmesini istiyor mu? (Kodun ve belgelerin önemli bölümü bir yapay zekâ asistanıyla
   üretildi; yönerge elimizde olmadığı için bunu değerlendiremedim.)
2. **Normalizasyon (O1):** `LIBRARY_ENTRY` ve `PAYMENT_ATTEMPT`'i "bilinçli denormalizasyon" olarak mı yazalım (önerim; şema değişmez),
   yoksa `amount`'ı "denemeye özgü tutar" kabul edip yalnızca `LIBRARY_ENTRY`'yi mi düzeltelim?
3. **Resmî proje yönergesini** (ara raporda kaynak [1], 3 sayfa) paylaşabilir misiniz? Teslim formatını (yalnızca PDF mi, kaynak kod
   arşivi/GitHub bağlantısı mı, demo videosu mu) doğrulamak için gerekli.
4. **Herkese açık depo:** ara ve final rapor PDF'leri (ad-soyad ve öğrenci numaraları) public GitHub deposunda. Bu kalsın mı?
5. **Moodle'a hangi dosya** yüklenecek? Downloads'taki 30.11 tarihli eski PDF/DOCX ile karışmaması için düzeltilmiş sürümü kim, hangi
   adla üretecek?

---

## 9. Ek: Düzeltme durumu (1 Aralık 2026, teslim adayı)

Yeni rapor: `dist/BIL372_OyunPort_Final_Rapor_TESLIM.pdf` (39 sayfa; düzenleme amaçlı Word sürümü `dist-ek/BIL372_OyunPort_Final_Rapor_TESLIM.docx`). Özgün 22 sayfalık PDF'in düzenlenebilir kaynağı bu makinede
bulunamadığından (Downloads'taki DOCX daha eski bir sürümdür) rapor, 22 sayfanın tamamı esas alınarak düzenlenebilir HTML/CSS
kaynağından (`docs/report/src/`) yeniden üretilmiştir; PDF üzerine katman bindirilmemiştir. SQL kesitleri, indeks tablosu ve
Şekil 4–5 derleme sırasında migration/kanıt dosyalarından otomatik alınır (`docs/report/tools/build.mjs`, `make_assets.py`).
Backend, frontend, migration, şema ve canlı veri değiştirilmemiştir; canlı veritabanında yalnızca salt okunur sorgu çalıştırılmıştır.

**U1 için düzeltme notu (bu denetimin kendi ifadesi):** §3'te PAYMENT_ATTEMPT için "3NF/BCNF ihlali" kesin yazılmıştı. Ek inceleme:
`payment_attempt_guard` tutarı yalnızca INSERT anında o anki kalem toplamıyla karşılaştırır; `order_item_guard` PENDING siparişte kalem
eklemeye/silmeye izin verdiğinden `order_id → amount` veritabanınca **garanti edilmez** (uygulama kuralı + veri özelliği: 53.943 çok
denemeli siparişte 0 farklı tutar). Doğru ifade koşulludur: zorlanan FD'lere göre BCNF; kural FD sayılırsa 3NF/BCNF ihlali (2NF).
LIBRARY_ENTRY'de `order_id → user_id` trigger ile zorlanır (BCNF ihlali, 3NF); `acquired_at = completed_at` yalnızca uygulama kuralı ve
veri özelliğidir (FD sayılırsa 2NF ihlali). Rapor ve `docs/NORMALIZASYON.md` bu ayrımla yazılmıştır
(kanıt: `docs/final-evidence/raw/normalization_fd_checks_live.txt`).

| # | Durum | Yeni raporda / depoda |
|---|---|---|
| U1 / O1 / D18 | **Düzeltildi** | Bölüm 4.2 (16 tablo BCNF; 2NF/3NF/BCNF adımları), Tablo 4.2 (LIBRARY_ENTRY 3NF, PAYMENT_ATTEMPT koşullu), yeni Bölüm 4.2.1 + Tablo 4.3 (DB kısıtı / uygulama kuralı / veri özelliği; NF etkisi; neden tutuldu; trigger tutarlılığı), Bölüm 7 sonuç cümlesi, `docs/NORMALIZASYON.md` |
| U2 / O3 | **Düzeltildi** | Q1–Q5, `v_order_summary`, V4 indeksleri V3/V4'ten derleme sırasında **birebir** alınır (dosya adı + satır aralığıyla) |
| U3 / O4 | **Düzeltildi** | 6.3: ROLLBACK yalnızca backend satırında (`CheckoutIT.rollbackLeavesNoPartialRecords`, test kancası); E2E satırında yok |
| U4 / D1 | **Düzeltildi** | 5.3 ve 5.5: V5 = 4 uygulama rolü; `db_admin` `db/init/01-create-db-admin.sh` ile |
| U5 / D2 | **Düzeltildi** | 5.7: 17 CSV (`user_role` SQL ile), 16,2 s / 130 s kaynaklı |
| U6 / D3 | **Düzeltildi** | 5.9: süre/hızlanma/shared hit 30.11 (CSV), maliyet 23.11 (`ozet.json`); tablo otomatik üretilir. Not: IX2* indeksli maliyeti `ozet.json`'da 5354,49 → 5.354 (eski PDF'te 5.355 yazıyordu) |
| U7 / D5 | **Düzeltildi** | 5.3: `base_game`/`dlc` DDL'i V1'den birebir (ON UPDATE RESTRICT ve BR05 yorumu dahil) |
| U8 / D6 | **Düzeltildi** | Bölüm 4 girişi ve 5.4 notu: test veritabanında otomatik test + canlıda salt okunur katalog sorgusu |
| U9 / D7 | **Düzeltildi** | Şekil 3 ve 5.1: HTTP (TLS yok) |
| U10 / D8 | **Düzeltildi** | Kapak: kod `3bda16c`; belge sürümü = `main` dalındaki final belge commit'i (yalnızca belge/diyagram/kanıt/betik) |
| U11 / D9 | **Düzeltildi** | 6.3: admin 9/9, müşteri 8/8, girişsiz 6/6 (1.12, canlı); 30.11 müşteri + eski token 9/9 |
| U12 / D10 | **Düzeltildi** | 2.2 not kutusu ve 3.1 tablosu: `product_classification`, `product_genre_minimum`, `product_developer_minimum` |
| U13 / D11 | **Düzeltildi** | 5.9 uyarı kutusu, Ek A, `README.md` §5: yalnızca izole/test veritabanı |
| U14 / D12 | **Düzeltildi** | 5.9 Q tablosu dipnotu: 30.11 tek koşu |
| O2 | **Düzeltildi** | Ekran görüntüleri kırpılıp tam genişlikte tek sütun (Şekil 6–14; Q5 sonucu ve EXPLAIN ayrı şekiller) |
| O5 | **Düzeltildi** | `evidence-manifest.md` yeniden yazıldı (tam SHA-256), `raw/diagram_render_verification.txt` Graphviz SVG'lerine göre yeniden üretildi (`docs/diagrams/verify_against_db.py`, PASS), 1.12 ham çıktıları `raw/2026-12-01/`, yeni kanıt ZIP'i |
| D4 | **Düzeltildi** | Şekil 5 yeniden çizildi: iki panel alt alta, lejant ayrı satırda, çakışma yok |
| D13 | **Düzeltildi** | Şekil 4 yeniden çizildi; STORE_ORDER etiketi ve hedef çizgisi açıklamalı (yıldız yok) |
| D14 | **Düzeltildi** | Şekil 1–2 tam yatay sayfa (279 mm); Ek B'de aynı SVG'lerin ≈ 1,7× büyütülmüş 3'er parçası |
| D15 | **Düzeltildi** | İçindekiler sayfa numaralı (iki geçişli derleme ile doğrulanır); başlıklar gövdeyle aynı |
| D16 | **Kısmen** | Kaynak [1] (ders proje rehberi) ara rapordaki künyesiyle eklendi; rehberin kendisi hâlâ elde değil (**BLOCKED**) |
| D17 | **Açık (belgelendi)** | 7.5'te yazıldı; kod değiştirme yasağı nedeniyle DEVELOPER yolu için otomatik test eklenmedi |
| Ekip katkısı | **Kapatıldı (ekip kararı)** | 7.2: eşit katkı, %50 / %50; tüm iş paketleri ortak ekip çalışması olarak yazıldı, bireysel görev ayrıntısı uydurulmadı; geçici etiket kaldırıldı |
| YZ notu | **Kapatıldı** | 7.3: yapay zekâ araçları kod, test ve belge hazırlığında kullanıldı, sonuçlar ekip tarafından denetlendi; yalnızca commit kayıtlarıyla doğrulanabilen araç (Anthropic Claude) adlandırıldı; yönerge adına kural uydurulmadı |

Eski dosyalar: `docs/BIL372_OyunPort_Final_Rapor.pdf` yeni PDF ile değiştirildi (düzeltme öncesi 22 sayfalık sürüm Git geçmişinde,
`45ea07a`). Kökteki düzeltme öncesi kopya `BIL372_OyunPort_Final_Rapor_Yusuf_Eren.pdf` (Git'teki sürümle bayt bayt aynı) ve 30.11 tarihli
`BIL372_final_evidence.zip` (142 dosyasının tamamı Git nesnesi olarak mevcut) karışıklığı önlemek için çalışma ağacından silindi. Downloads'taki
30.11 tarihli PDF/DOCX proje dışındadır ve teslimde kullanılmamalıdır. Teslim dosyaları yalnızca `dist/` altındaki üç dosyadır.
