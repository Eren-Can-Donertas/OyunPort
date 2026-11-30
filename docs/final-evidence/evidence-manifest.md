# Kanıt dosyaları manifesti

Klasör: `docs/final-evidence/` · Hazırlanma: 30 Kasım 2026 · Kod tabanı: commit `5819484` + commit edilmemiş JWT
güvenlik düzeltmesi (`test-results.md` §4). Bütün sayılar gerçekten çalıştırılmış komutlardan alınmıştır; hiçbir değer
elle uydurulmamıştır. Gizli değer (JWT_SECRET, `.env`) ve kişisel veri içermez (paketlemeden önce otomatik tarandı).

## Ana belgeler

| Dosya | İçerik | Nasıl üretildi | SHA-256 (ilk 16) |
|---|---|---|---|
| `test-results.md` | Test komutları, sonuçlar, tarih, commit; JWT güvenlik testlerinin 7 maddesi; değişen dosyalar | §1–§4'teki komutların çıktıları | ca5890f005ff5d0b |
| `database-statistics.md` | Tablo/constraint/trigger/view/indeks sayıları ve adları, satır sayıları, 17 tutarlılık denetimi | Canlı veritabanında salt okunur katalog ve `count(*)` sorguları; `datagen/sql/30_validate.sql` | 2d7a00934d73031c |
| `business-rules.md` | Checkout (T1/T2), DLC, ROLLBACK, eşzamanlılık, RLS/roller/JWT ve BR06 doğrulamaları | Entegrasyon testleri + izole yığında uçtan uca kontroller + canlı salt okunur denetim | cb1f10be187c9a72 |
| `analytics.md` | Q1–Q5 açıklamaları, yapı denetimi, gerçek sonuç özetleri ve süreler | Canlı veritabanında salt okunur `SELECT` ve `EXPLAIN (ANALYZE, BUFFERS)` | bd29f9532fa1ca87 |
| `index-benchmarks.csv` | 8 indeks deneyi × 2 ölçüm (23.11 ve 30.11): ortanca/min/max ms, oran, plan türleri, buffer, tahmin/gerçek satır. **IX2 yavaşlaması (0,73× / 0,75×) dahil** | `perf/results/ozet.json` (23.11) ve izole yığında yeniden üretim (30.11) | beebb8fdd011a514 |
| `environment.md` | Ana makine, servis ve kütüphane sürümleri; kurulum ve test komutları | Konteyner içi `java -version`, `nginx -v`, `postgres --version`, jar içeriği, `package.json` | ca8240c79635b9a5 |
| `demo-guide.md` | Değerlendirme demosunun adım adım akışı (müşteri, yönetici, DB, güvenlik, performans) | Elle yazıldı; içindeki DB komutu izole yığında denendi | 5e65114c6f535966 |

## Ham kanıtlar (`raw/`)

| Dosya | İçerik | SHA-256 (ilk 16) |
|---|---|---|
| `raw/backend_mvn_test_summary.txt` | `scripts/mvn.sh test` özet satırları: 86 test, 0 hata | f2942b83296b919a |
| `raw/backend_tests_detail.md` | 86 testin adı, açıklaması, sonucu, süresi (Surefire XML'den) | 84826d0cb27ca20e |
| `raw/frontend_test_build.txt` | Vitest 33/33 ve `vite build` çıktısı | ed54789446c66290 |
| `raw/e2e_smoke_isolated_after_fix.txt` | Uçtan uca duman testi 22/22 (izole yığın, düzeltme sonrası) | 9eaa6a7520ec0d96 |
| `raw/extra_scenarios_isolated_after_fix.txt` | Ek senaryolar 18/18 (kayıt, DLC, yetkisiz erişim, paralel ödeme) | 4fd418b2c5b2bed4 |
| `raw/jwt_check_before_fix_live.txt`, `raw/jwt_check_before_fix_isolated.txt` | Düzeltme **öncesi** güvenlik kontrolü: 5/6 FAIL (sahte token'lar 200) | 336704a6bfd71075 (ikisi aynı) |
| `raw/jwt_check_after_fix_live_customer.txt`, `raw/jwt_check_after_fix_isolated_customer.txt` | Düzeltme **sonrası**: 9/9 PASS (sahte token'lar ve eski meşru token 401; yeni giriş 200) | 576419574f926c53 (ikisi aynı) |
| `raw/jwt_check_after_fix_live_admin.txt`, `raw/jwt_check_after_fix_isolated_admin.txt` | Düzeltme sonrası admin girişiyle 9/9 PASS | 0e7f9d20eba3414c (ikisi aynı) |
| `raw/backend_startup_jwt_variants.txt` | Backend konteyneri: secret yok / eski varsayılan / yer tutucu → çıkış 1; güçlü → healthy (yalnızca ilgili log satırları) | a6a03679b2c9e9be |
| `raw/live_db_row_counts.txt` | Canlı veritabanı 18 tablo satır sayısı (düzeltme sonrası) | 42ed899a448a94e8 |
| `raw/live_db_validation_read_only.txt` | `30_validate.sql` tam çıktısı (17/17 OK, tablo boyutları) | 8b8c2368db4fc285 |
| `raw/analytics_q1_q5_live.txt`, `raw/analytics_q1_q5_times_live.txt` | Q1–Q5 sonuç özetleri ve süreleri | 2a696107bda83d5b, 2a3d99b07315ba06 |
| `raw/schema_diagram_vs_database.txt` | `docs/SEMA.md` ilişkisel diyagramının canlı şemayla otomatik karşılaştırması (ilk kontrol): 18/18 tablo ve sütunlar, 22/22 ilişki aynı | 9ef210bc8272efed |

## Ekran görüntüleri (`screenshots/`)

Gerçek uygulama (düzeltilmiş backend, tam veri, izole yığın) üzerinde headless Chrome ile `scripts/screenshots.mjs`
mantığıyla alındı (30.11.2026). Ödeme ekranlarında form gerçekten kullanıldı (önce "Kart reddedildi", sonra "Başarılı").

| Dosya | Ekran |
|---|---|
| `01_magaza_katalog.png` | Mağaza, filtreler, 4.884 ürün |
| `02_urun_detay_ana_oyun.png`, `03_urun_detay_dlc.png` | Ana oyun ve DLC detayı |
| `04_sepet_dogrulama.png` | Sepet (ana oyun + DLC, sunucu doğrulaması) |
| `05_odeme_basarisiz_failed.png`, `06_odeme_yeniden_deneme_basarili.png` | FAILED deneme ve yeniden deneme ile COMPLETED |
| `07_siparislerim.png`, `08_kutuphanem.png`, `09_istek_listem.png`, `10_yorumlarim.png`, `11_profil.png` | Müşteri ekranları |
| `12_musteri_admin_yetkisiz.png` | Müşterinin admin sayfasına erişiminin reddi |
| `13_admin_katalog.png`, `14_admin_rapor_q1.png`, `15_admin_rapor_q5_explain.png` | Admin katalog, Q1 raporu, Q5 + canlı EXPLAIN |
| `16_magaza_mobil_375px.png` | 375 px mobil görünüm |

## Diyagramlar

| Dosya | İçerik | Doğrulama | SHA-256 (ilk 16) |
|---|---|---|---|
| `schema.png` | İlişkisel şema (`docs/SEMA.md` §2 Mermaid erDiagram): 18 tablo, sütun tipleri, PK/FK/UK işaretleri, 22 ilişki ve kardinaliteler. 9216×4266 px | Kaynak sütunları ve FK çiftleri canlı katalogla aynı; render edilen SVG'de 18 varlık kutusu ve 22 ilişki çizgisi | d79d46c927714ffb |
| `eer.png` | Kavramsal EER (`docs/SEMA.md` §1, Chen gösterimi): 13 entity, 14 ilişki, total+disjoint specialization (`d`), weak entity ORDER_ITEM ve identifying CONTAINS. 8592×4620 px | 18 tablonun ve 22 FK'nin her biri bir EER öğesine eşlendi; render edilen SVG'de 28 düğüm, 32 kenar | 08ccf6d381892907 |
| `raw/diagram_render_verification.txt` | Yukarıdaki doğrulamanın tam çıktısı (SONUÇ: PASS) ve render yöntemi | — | 87b0f8f238b053a3 |

**Render yöntemi:** mermaid 11.4.1 (npm tarball SHA-512, registry `dist.integrity` ile doğrulandı), kütüphane HTML içine gömülü;
Google Chrome headless **varsayılan sandbox açık**, ek güvenlik bayrağı yok, geçici profil; mermaid `securityLevel: 'strict'`; 3× ölçek.
**Gösterim notu:** Mermaid flowchart bağlantılarına ok ucu çizer; EER'de (Chen gösterimi) okların yön anlamı yoktur.
Kalın çizgiler total participation'ı, `[[ORDER_ITEM]]` weak entity'yi, altıgen `CONTAINS` identifying ilişkiyi gösterir.

Elle çekilmesi önerilen ek ekran (isteğe bağlı): Admin Katalog'da yeni ürün oluşturma formu (ana oyun ve DLC alanları) —
mevcut otomatik ekranlarda yalnızca liste görünümü var.

## ZIP paketi: `BIL372_final_evidence.zip`

Proje kökündedir (Git tarafından izlenmez). İçerik: bu klasörün tamamı; `docs/final-audit.md`; `docs/` altındaki rapor
belgeleri (`IZLENEBILIRLIK`, `TASARIM_NOTLARI`, `SEMA`, `NORMALIZASYON`, `PERFORMANS`, `TEST_SONUCLARI`, `ILERLEME`);
23.11 kanıtları (`docs/kanit/`); indeks deneyi ham çıktıları ve sorguları (`perf/results/`, `perf/queries/`); DDL/trigger/view/
indeks/yetki migration'ları (`backend/src/main/resources/db/migration/`); yükleme ve doğrulama SQL'leri (`datagen/sql/`); `README.md`.

**Bilinçli olarak dahil edilmeyenler:** `.env` ve tüm gizli değerler; sentetik veri CSV'leri (≈190 MB) ve veritabanı dökümleri;
`node_modules`, derleme çıktıları; ara rapor PDF'i (ekip üyelerinin ad ve öğrenci numaralarını içerir).
Paketlemeden önce tüm metin dosyaları JWT değerleri, eski varsayılan anahtar, ekip adları/öğrenci numaraları, ev dizini
yolları ve test alanı dışı e-posta adresleri için tarandı: eşleşme yok.
