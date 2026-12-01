# Kanıt dosyaları manifesti

Klasör: `docs/final-evidence/` · Güncelleme: **1 Aralık 2026** (ilk sürüm 30.11.2026) · Kod: `main @ 3bda16c` (backend/frontend/migration; `45ea07a` yalnızca belge/diyagram ekler) · Belgeler: `main` dalındaki final belge commit'i (`docs(final): finalize OyunPort report and delivery evidence`).

Bütün sayılar gerçekten çalıştırılmış komutlardan alınmıştır; hiçbir değer elle uydurulmamıştır. Canlı veritabanında yalnızca salt okunur sorgular çalıştırılmış, yazan testler Testcontainers veya izole `oyunport-audit` yığınında koşulmuştur. Gizli değer (JWT_SECRET, `.env`, parolalar, token'lar) içermez. SHA-256 değerleri bu manifest yazılırken hesaplanmıştır (manifestin kendisi hariç).

## Ana belgeler

| Dosya | İçerik | Boyut (bayt) | SHA-256 |
|---|---|---|---|
| `test-results.md` | 30.11 test komutları ve sonuçları; JWT güvenlik testlerinin 7 maddesi; değişen dosyalar | 7902 | `ca5890f005ff5d0bf585cdf6ea858c8438e24f824c439a6a086fab4e3f3a4360` |
| `database-statistics.md` | Şema nesne sayıları ve adları, satır sayıları, 17 tutarlılık denetimi (canlı, salt okunur, 30.11) | 7584 | `2d7a00934d73031c7c2313818f73a720a420b2c87aa3141163ae14c8de54ccf3` |
| `business-rules.md` | Checkout (T1/T2), DLC, ROLLBACK, eşzamanlılık, RLS/roller/JWT ve BR06 doğrulamaları | 7035 | `cb1f10be187c9a724719311e8f81d9494001b0472102f9fd0308cbbc1581e523` |
| `analytics.md` | Q1–Q5 açıklamaları, yapı denetimi, gerçek sonuç özetleri ve süreler (canlı, salt okunur) | 5376 | `bd29f9532fa1ca8703e46eda334dde7649416c9cccaa96d46fdf0f16e74fbb7f` |
| `index-benchmarks.csv` | 8 indeks deneyi × 2 ölçüm (23.11 ve 30.11): ortanca/min/max ms, oran, plan türleri, buffer; IX2 yavaşlaması dahil. Final raporu indeks tablosu ve Şekil 5 bu dosyadan üretilir | 8589 | `beebb8fdd011a51464b2fc7d2a9b20bf5251b1473be7d5faba2c3bdf46a22d5e` |
| `environment.md` | Ana makine, servis ve kütüphane sürümleri; kurulum ve test komutları | 3577 | `ca8240c79635b9a5ecff20178148139b2f43f89cc388f70e9b377954393d324c` |
| `demo-guide.md` | Değerlendirme demosunun adım adım akışı | 3961 | `5e65114c6f535966c501b188ee43e07a2733c2c843da6f4027ca295028d4bf89` |

## Diyagramlar (Graphviz; final raporu Şekil 1–2 ve Ek B)

| Dosya | İçerik | Boyut (bayt) | SHA-256 |
|---|---|---|---|
| `eer.svg` | Kavramsal EER (Chen/Elmasri), Graphviz 2.43.0 — `docs/diagrams/eer.py` + `post.py`; final raporu Şekil 1 ve Ek B1–B3 | 52409 | `260008ca1a8471204f23119a3bce2d3d751824b66c13120872d90c7dd8511d5a` |
| `eer.png` | eer.svg'nin PNG hâli (`rsvg-convert -z 3`, docs/diagrams/README.md); 7332×3728 px | 1641537 | `281d3cdf0ff5967f2fbd5b192e5ae1f99254d9ffccfc3fa6348460999f0d0092` |
| `schema.svg` | İlişkisel şema, Graphviz 2.43.0 — `docs/diagrams/schema.py` (V1'den); final raporu Şekil 2 ve Ek B4–B6 | 61634 | `f5e2dec95cb084d642030c349934dec448c4534168d3a6b30a8546b6ecc5ab7f` |
| `schema.png` | schema.svg'nin PNG hâli (`rsvg-convert -z 3`); 5576×3096 px | 1072320 | `d5cd8e0767b3aaccd8882184b4a8340839a75eb76016d363bae8d82cd34543ce` |

## Ham kanıtlar (`raw/`)

| Dosya | İçerik | Boyut (bayt) | SHA-256 |
|---|---|---|---|
| `raw/analytics_q1_q5_live.txt` | Q1–Q5 sonuç özetleri (30.11, canlı) | 3652 | `2a696107bda83d5bb9324ef8f573985807177ea26a2faaade28917e1a34371d3` |
| `raw/analytics_q1_q5_times_live.txt` | Q1–Q5 tek koşu Execution Time (30.11, canlı); rapor 5.9 Q tablosu | 255 | `2a3d99b07315ba0694f52d0c756a3b782205de44f60585cb94149f5f6baeda9d` |
| `raw/backend_mvn_test_summary.txt` | 30.11 `scripts/mvn.sh test` özet satırları: 86 test, 0 hata | 1308 | `f2942b83296b919acc65378ee756fad9b6bd48a23c5e33fb39d72b367b46cb0d` |
| `raw/backend_startup_jwt_variants.txt` | Backend: secret yok / eski varsayılan / yer tutucu → çıkış 1; güçlü → healthy | 1301 | `a6a03679b2c9e9bea4d19512647dd3ae46f78b43e4ca4a8a60010f2155bd86d8` |
| `raw/backend_tests_detail.md` | 86 testin adı, açıklaması, sonucu, süresi (30.11 Surefire XML'den) | 13124 | `84826d0cb27ca20ee0f600dfeb7fe259f0e9ffd0a681433490cae89dee54a255` |
| `raw/diagram_render_verification.txt` | 1.12: Graphviz eer.svg/schema.svg ↔ canlı katalog (tablo, sütun sırası, 22 FK, 5 CASCADE; EER 13 varlık + 14 ilişki), boyut ve SHA-256 — SONUÇ: PASS (`docs/diagrams/verify_against_db.py`) | 2727 | `acd5b7f2da5b6a249560f5784ea5e6cc7cd3f56f761b97d1b6e9a9454ee2f180` |
| `raw/e2e_smoke_isolated_after_fix.txt` | 30.11 uçtan uca duman testi 22/22 (izole yığın) | 1400 | `9eaa6a7520ec0d96b808fc694934079a4263c6412d8a780f93a996bdf813c2a7` |
| `raw/extra_scenarios_isolated_after_fix.txt` | 30.11 ek senaryolar 18/18 (izole yığın) | 1737 | `4fd418b2c5b2bed455e92c36af98dff3b8aafb7818abde60dbc3e1f12f125924` |
| `raw/frontend_test_build.txt` | 30.11 Vitest 33/33 ve `vite build` çıktısı | 326 | `ed54789446c662904fa57a8bc65765b689605c99b28782f56d092d66802b0fe9` |
| `raw/jwt_check_after_fix_isolated_admin.txt` | Düzeltme sonrası admin 9/9 — izole | 776 | `0e7f9d20eba3414c7b96bb57107528e87717ebbce5fd4e91fe0054081138c52a` |
| `raw/jwt_check_after_fix_isolated_customer.txt` | Düzeltme sonrası müşteri + eski meşru token 9/9 — izole | 837 | `576419574f926c53d4f2475a230868322ee40a9aea94fdaf8e2b9480ddc70a3e` |
| `raw/jwt_check_after_fix_live_admin.txt` | Düzeltme sonrası admin 9/9 — canlı | 776 | `0e7f9d20eba3414c7b96bb57107528e87717ebbce5fd4e91fe0054081138c52a` |
| `raw/jwt_check_after_fix_live_customer.txt` | Düzeltme sonrası müşteri + eski meşru token 9/9 — canlı | 837 | `576419574f926c53d4f2475a230868322ee40a9aea94fdaf8e2b9480ddc70a3e` |
| `raw/jwt_check_before_fix_isolated.txt` | JWT düzeltmesi öncesi — izole | 547 | `336704a6bfd710758fe93b8b4fca49aa2ccf8a2ae6973d54dfdf6c31de42db05` |
| `raw/jwt_check_before_fix_live.txt` | JWT düzeltmesi öncesi: 5/6 FAIL (sahte token'lar 200) — canlı | 547 | `336704a6bfd710758fe93b8b4fca49aa2ccf8a2ae6973d54dfdf6c31de42db05` |
| `raw/live_db_row_counts.txt` | Canlı veritabanı 18 tablo satır sayısı (30.11); Şekil 4 bu dosyadan üretilir | 289 | `42ed899a448a94e87017d80fcfb2b2ce0c31bad8b92075807f35397f5c7fe24c` |
| `raw/live_db_validation_read_only.txt` | 30.11 `30_validate.sql` tam çıktısı (17/17 OK) | 3760 | `8b8c2368db4fc285dab206f05efafa9641f9c09a18a1936552062f3ae68df528` |
| `raw/normalization_fd_checks_live.txt` | 1.12: normalizasyon FD kontrolleri (LIBRARY_ENTRY order_id→user_id, acquired_at; PAYMENT_ATTEMPT order_id→amount) — canlı, salt okunur; rapor Tablo 4.3 | 3904 | `8ef8ae3dae82847b823d55898de3b4eb5af656600263a10b4398d31e3e72c2dd` |
| `raw/schema_diagram_vs_database.txt` | 30.11: `docs/SEMA.md` Mermaid ilişkisel diyagramının canlı şemayla karşılaştırması (18/18, 22/22) — tarihsel kayıt | 219 | `9ef210bc8272efede77b12f547cfedbcea63b877cf709c2d5a811ec49e462f05` |

## 1 Aralık 2026 yeniden koşuları (`raw/2026-12-01/`)

| Dosya | İçerik | Boyut (bayt) | SHA-256 |
|---|---|---|---|
| `raw/2026-12-01/README.md` | 1.12 yeniden koşu klasörünün açıklaması | 1444 | `8813bbfde1272ee6b849720ec5badda8f068bf3f7629535da9ae7888c891a9be` |
| `raw/2026-12-01/backend_mvn_test.log` | 1.12 backend 86/86 (Testcontainers) | 3535 | `797f8401f173bc2c8f40609dfaf90291cebf06461fea85121bf2ee31f94b55b2` |
| `raw/2026-12-01/e2e_smoke_isolated.txt` | 1.12 smoke 22/22 (izole `oyunport-audit`) | 1406 | `349ad52f187dae44cd910993d5e9df1d9d6522589bf547a0ae75fb1d7a3a0888` |
| `raw/2026-12-01/extra_scenarios_isolated.txt` | 1.12 ek senaryolar 18/18 (izole) | 1737 | `4fd418b2c5b2bed455e92c36af98dff3b8aafb7818abde60dbc3e1f12f125924` |
| `raw/2026-12-01/frontend_test_build.txt` | 1.12 frontend 33/33 + derleme | 326 | `c01a6c2924921715b962a744e384dd5fd64a89e9db460f3148c09c6a1dd50170` |
| `raw/2026-12-01/jwt_check_live_admin.txt` | 1.12 JWT admin 9/9 (canlı, giriş + GET) | 776 | `0e7f9d20eba3414c7b96bb57107528e87717ebbce5fd4e91fe0054081138c52a` |
| `raw/2026-12-01/jwt_check_live_customer.txt` | 1.12 JWT müşteri 8/8 (canlı) | 696 | `68d4285d8183fc0f88b669d52bf0ca683dfab79c563649975c75fb07759629e4` |
| `raw/2026-12-01/jwt_check_live_no_login.txt` | 1.12 JWT girişsiz 6/6 (canlı) | 547 | `28eea797b8105a15f99aec8d1e9077806db36acb945a85f6f49989d586aa38e8` |
| `raw/2026-12-01/live_catalog_checks_read_only.txt` | 1.12 şema sayıları, FK davranışları, roller, satır sayıları (canlı, salt okunur) | 1091 | `d6daa79950258d23f5df0382a6f2df8c218dbc2dccaca30334bb71018514365a` |
| `raw/2026-12-01/live_db_validation_read_only.txt` | 1.12 `30_validate.sql` 17/17 OK (canlı, salt okunur) | 3760 | `8b8c2368db4fc285dab206f05efafa9641f9c09a18a1936552062f3ae68df528` |

## Ekran görüntüleri (`screenshots/`, 30.11, izole yığın, gerçek uygulama; rapordaki şekiller bunların kırpılmış hâlidir)

| Dosya | İçerik | Boyut (bayt) | SHA-256 |
|---|---|---|---|
| `screenshots/01_magaza_katalog.png` | Mağaza, filtreler (rapor Şekil 6, kırpılmış) | 272627 | `cbf8a63da552bc04b0c1bf04e4443408bef3bba167719b2328200128ec9bf014` |
| `screenshots/02_urun_detay_ana_oyun.png` | Ana oyun detayı, 16 DLC (Şekil 7) | 295019 | `7afb7756008b50b70e98d2692e2050ec7484676df37e6c435b721f06c841a345` |
| `screenshots/03_urun_detay_dlc.png` | DLC detayı | 87175 | `2d73608151bfac1e0c933c8c83f0fc522d3fcedab1a4e4f67fa74e5466afdfbb` |
| `screenshots/04_sepet_dogrulama.png` | Sepet (sunucu doğrulaması) | 82950 | `51e8885b6ccb7ae9470bc1bdd2010c677f10a4fae6fca0a855cbaeb7e8a527bc` |
| `screenshots/05_odeme_basarisiz_failed.png` | FAILED deneme (Şekil 8) | 107775 | `9c92f93ddd25205af948f23667c97dd50572d634b1bdcade6d0897215c9eaddf` |
| `screenshots/06_odeme_yeniden_deneme_basarili.png` | Yeniden deneme → COMPLETED (Şekil 9) | 94326 | `d0fc41ac78d05a9abf6d55df5116e2eae08554c751c87db3810cfb6b1a1d842d` |
| `screenshots/07_siparislerim.png` | Siparişlerim | 69463 | `5f6342907a429541f3860ae2bf3aceeb0160380868852719469d98384ef15a7c` |
| `screenshots/08_kutuphanem.png` | Kütüphane (Şekil 10) | 154880 | `464bc36262093705531101fd41d83e49a06599bc650fd4f398cde20ffa011599` |
| `screenshots/09_istek_listem.png` | İstek listesi | 43292 | `5468b434199788c8680fd649e6c528b7dcc52f49e9ba01f623b1818a4258abb5` |
| `screenshots/10_yorumlarim.png` | Yorumlarım | 66264 | `61e401f7725c62da8252456730c71e2ec1c8baab2ed8d310107951e8316e8cb5` |
| `screenshots/11_profil.png` | Profil | 76413 | `e6d84a48feabdaf5080ecafdbde1803566baf3bc690c09c0103d76b5a6092b5f` |
| `screenshots/12_musteri_admin_yetkisiz.png` | Müşterinin admin sayfası reddi (Şekil 11) | 44197 | `8cf76a5c2d9beaf5914c74350b0024828b4cc365a2bca788da3eac984bf8d73f` |
| `screenshots/13_admin_katalog.png` | Admin katalog (Şekil 12) | 397067 | `d36db08b7b58e07bfa9732bbc7603b7c40a918addd591fb5383c665b38d4af34` |
| `screenshots/14_admin_rapor_q1.png` | Admin Q1 raporu | 170324 | `597d9b721ff300af750a4ee478d8508b753523a444a493d322073bea5dc158ee` |
| `screenshots/15_admin_rapor_q5_explain.png` | Admin Q5 + canlı EXPLAIN (Şekil 13–14) | 375454 | `4660da2d2c80f8e7d25670b676136162eb53fc5ddf1948f2c1787aa68c1b3984` |
| `screenshots/16_magaza_mobil_375px.png` | 375 px mobil görünüm | 217497 | `66611dd64164313a2db42023f2760ced0d618f9a34e302be2e38fe1ec6e00370` |

## Değişiklik notu (1.12.2026)

- `eer.png` / `schema.png` artık Graphviz çıktısıdır (`45ea07a`); 30.11 manifestindeki Mermaid PNG açıklamaları (9216×4266, 8592×4620) ve eski SHA değerleri geçersizdir. `eer.svg` ve `schema.svg` manifeste eklendi.
- `raw/diagram_render_verification.txt` Graphviz SVG'lerine göre yeniden üretildi; `raw/normalization_fd_checks_live.txt` ve `raw/2026-12-01/` eklendi.
- Eski `BIL372_final_evidence.zip` (30.11) teslimde kullanılmaz; güncel paket `dist/BIL372_OyunPort_Kanit_TESLIM.zip`'tir.

## Teslim kanıt paketi: `dist/BIL372_OyunPort_Kanit_TESLIM.zip`

İçerik: bu klasörün tamamı; `docs/final-review/FINAL_REVIEW.md`; `docs/final-audit.md`; `docs/` altındaki rapor belgeleri (`IZLENEBILIRLIK`, `TASARIM_NOTLARI`, `SEMA`, `NORMALIZASYON`, `PERFORMANS`, `TEST_SONUCLARI`, `ILERLEME`); `docs/diagrams/`; 23.11 kanıtları (`docs/kanit/`); indeks deneyi ham çıktıları ve sorguları (`perf/`); migration'lar; `datagen/sql/`; `README.md`; paket içi `SHA256SUMS.txt`.

**Bilinçli olarak dahil edilmeyenler:** `.env` ve tüm gizli değerler; sentetik veri CSV'leri ve veritabanı dökümleri; `node_modules`, derleme çıktıları; eski ZIP ve eski rapor PDF'leri. Paketleme öncesi metin dosyaları JWT değerleri, eski varsayılan anahtar, `.env` içeriği, ev dizini yolları ve kişisel e-posta adresleri için otomatik taranır.
