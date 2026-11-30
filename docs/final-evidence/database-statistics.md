# Veritabanı istatistikleri (canlı veritabanı)

- **Kaynak:** Docker Compose projesi `oyunport`, veritabanı `oyunport` (PostgreSQL 16.14), volume `oyunport_pgdata`.
- **Tarih:** 30 Kasım 2026. Tüm sorgular `default_transaction_read_only=on` oturumunda çalıştırıldı (veri değiştirilmedi).
- **Veri kaynağı:** `datagen/generate.py --scale full --seed 372` ile üretilip `datagen/load.sh` ile yüklenen sentetik veri
  (23.11.2026) + o tarihteki duman testi/ekran görüntüsü çalıştırmalarının yaptığı 4 gerçek satın alma.
- Veritabanı boyutu: **498 MB**.

## 1. Şema nesneleri

| Nesne | Sayı | Ayrıntı |
|---|---|---|
| Tablo | 18 | ara rapor §4.1 ve §4.3 ile birebir (sütun adları ve sırası Mermaid şemasıyla otomatik karşılaştırıldı) |
| PRIMARY KEY | 18 | |
| FOREIGN KEY | 22 | silme/güncelleme davranışları rapor §5 ile aynı (`SchemaConstraintsIT.foreignKeyActionsMatchReport`) |
| UNIQUE kısıtı | 8 | aşağıda |
| Kısmi UNIQUE indeks | 2 | `uq_one_successful_payment`, `uq_play_session_one_open` |
| CHECK | 22 | aşağıda |
| BEFORE trigger | 8 | aşağıda |
| Constraint trigger (DEFERRABLE INITIALLY DEFERRED) | 10 | aşağıda |
| View | 12 | 2'si `security_invoker` (RLS uygulanır), 10'u sahip yetkisiyle (rapor view'ları) |
| İndeks (toplam) | 41 | 18 PK + 8 UQ + 2 kısmi UQ + 13 ikincil |
| Fonksiyon | 15 | 12 trigger fonksiyonu + `app_current_user_id` + `api_register_customer` + `api_login_lookup` |
| RLS etkin tablo / politika | 9 / 17 | |
| Flyway migration | 6 | V1–V6, hepsi başarılı |

### UNIQUE ve kısmi UNIQUE

| Tablo | Ad | Tanım | Kural |
|---|---|---|---|
| app_user | uq_app_user_email | (email) | |
| app_role | uq_app_role_name | (role_name) | |
| genre | uq_genre_name | (name) | |
| store_order | uq_store_order_checkout_key | (checkout_key) | T1 idempotency |
| order_item | uq_order_item_order_product | (order_id, product_id) | BR03 |
| payment_attempt | uq_payment_attempt_request_key | (request_key) | T2 idempotency |
| library_entry | uq_library_entry_user_product | (user_id, product_id) | BR02 |
| library_entry | uq_library_entry_source_item | (order_id, line_no) | SOURCES 0..1:1 |
| payment_attempt | uq_one_successful_payment | (order_id) WHERE status = 'SUCCESS' | BR09 |
| play_session | uq_play_session_one_open | (library_id) WHERE ended_at IS NULL | tek açık oturum |

### CHECK kısıtları (22)

`ck_app_user_display_name`, `ck_app_user_email` (küçük harf + biçim), `ck_app_user_password_hash`, `ck_app_role_name` (CUSTOMER/ADMIN),
`ck_publisher_name`, `ck_developer_name`, `ck_genre_name`, `ck_product_list_price` (≥ 0), `ck_product_title`,
`ck_base_game_requirements`, `ck_dlc_not_self`, `ck_dlc_summary`, `ck_store_order_status` (PENDING/COMPLETED/CANCELLED),
`ck_store_order_completed_at` (COMPLETED ⇔ completed_at dolu), `ck_store_order_completed_after_created`, `ck_order_item_line_no` (> 0),
`ck_order_item_price` (≥ 0), `ck_payment_attempt_amount` (≥ 0), `ck_payment_attempt_status` (SUCCESS/FAILED),
`ck_play_session_interval` (ended_at ≥ started_at), `ck_review_rating` (1–5), `ck_review_updated`.

### Trigger'lar (18)

| Tablo | Trigger | Tür | Olay | Kural |
|---|---|---|---|---|
| base_game / dlc | base_game_disjoint / dlc_disjoint | BEFORE | INSERT, UPDATE OF product_id | BR01 disjoint |
| product, base_game, dlc | product_subtype_total, base_game_subtype_total, dlc_subtype_total | DEFERRED | INSERT / DELETE, UPDATE | BR01 total |
| product, product_genre, product_developer | product_classification, product_genre_minimum, product_developer_minimum | DEFERRED | INSERT / DELETE, UPDATE | ≥ 1 genre ve developer |
| store_order, order_item | store_order_has_items, order_item_minimum | DEFERRED | INSERT / DELETE | BR04 ≥ 1 kalem |
| store_order | store_order_state | BEFORE | INSERT, UPDATE | BR08/BR09 durum makinesi |
| order_item | order_item_guard | BEFORE | INSERT, UPDATE, DELETE | BR07/BR08 |
| payment_attempt | payment_attempt_guard | BEFORE | INSERT, UPDATE, DELETE | BR09 PENDING şartı, BR04 tutar, geçmiş değişmez |
| payment_attempt | payment_success_completes_order | DEFERRED | INSERT (SUCCESS) | BR09 |
| library_entry | library_entry_source | DEFERRED | INSERT | BR04 kaynak, BR05 DLC ön koşulu |
| library_entry | library_entry_immutable | BEFORE | UPDATE, DELETE | BR02 kalıcı sahiplik |
| play_session | play_session_guard | BEFORE | INSERT, UPDATE | BR06 |
| review | review_update | BEFORE | UPDATE | BR06 |

### İkincil indeksler (13)

Rapor §8.2 adayları: `ix_store_order_user_created (user_id, created_at DESC)`, `ix_store_order_completed (completed_at, order_id) WHERE status='COMPLETED'`,
`ix_order_item_product_order (product_id, order_id)`, `ix_play_session_library_started (library_id, started_at)`,
`ix_product_publisher_release (publisher_id, release_date)`.
FK destek: `ix_dlc_base_game`, `ix_library_entry_product`, `ix_payment_attempt_order`, `ix_product_developer_developer`,
`ix_product_genre_genre`, `ix_review_base_game`, `ix_user_role_role`, `ix_wishlist_product`.

## 2. Satır sayıları (`count(*)`)

| Tablo | Satır | Rapor §8.1 hedefi |
|---|---|---|
| app_user | 40.001 | 40.000 |
| app_role / user_role | 2 / 40.002 | |
| publisher / developer / genre | 250 / 600 / 18 | |
| product (base_game / dlc) | 5.000 (4.000 / 1.000) | 5.000 (≈4.000 / ≈1.000) |
| product_genre / product_developer | 8.462 / 6.028 | |
| **store_order** | **300.004** — COMPLETED 269.707, PENDING 15.297, CANCELLED 15.000 | 300.000; **en az 250.000 koşulu sağlandı** |
| order_item | 599.882 | ≈600.000 |
| payment_attempt | 351.018 (FAILED 81.311) | ≥ 300.000 |
| library_entry | 539.420 | ≈540.000 |
| play_session | 1.000.002 | 1.000.000 |
| review | 80.002 | 80.000 |
| wishlist | 150.000 | 150.000 |

Bu sayılar, 30.11.2026 denetimi sırasında alınan sayılarla **18 tablonun tamamında aynıdır** (JWT düzeltmesi ve yeniden
başlatma sonrasında tekrar sayıldı).

En büyük tablolar (tablo / indeks boyutu): play_session 57 MB / 52 MB, store_order 47 MB / 48 MB, library_entry 39 MB / 49 MB,
order_item 35 MB / 54 MB, payment_attempt 28 MB / 38 MB.

## 3. Tutarlılık denetimleri (`datagen/sql/30_validate.sql`, salt okuma)

| Kural | İhlal |
|---|---|
| BR01 alt türü tam olarak bir olmayan ürün | 0 |
| §4.2 genre veya developer bağlantısı olmayan ürün | 0 |
| BR04 kalemsiz sipariş | 0 |
| BR09 COMPLETED ama SUCCESS ödemesi tam olarak bir değil | 0 |
| BR09 COMPLETED olmayan siparişte SUCCESS ödeme | 0 |
| BR04 ödeme tutarı kalem toplamından farklı | 0 |
| BR04 tamamlanmış kalem olup kütüphane kaydı olmayan | 0 |
| BR04 kütüphane kaydı tamamlanmamış siparişten | 0 |
| BR04 kütüphane kullanıcı/ürün kaynak kalemle tutarsız | 0 |
| BR02 aynı kullanıcı-ürün için birden fazla sahiplik | 0 |
| BR05 ana oyunu olmadan DLC sahipliği | 0 |
| BR06 DLC üzerinde oynama oturumu | 0 |
| BR06 edinimden önce başlayan oturum | 0 |
| §5 ended_at < started_at | 0 |
| BR06 sahip olunmayan oyuna yorum | 0 |
| BR06 puan 1–5 dışında | 0 |
| §5 completed_at < created_at | 0 |

Ek eşleşmeler: tamamlanmış kalem = kütüphane kaydı (**539.420 = 539.420**); COMPLETED sipariş = SUCCESS ödeme
(**269.707 = 269.707**); 88.592 DLC sahipliğinin 13.920'sinde ana oyun aynı siparişte, 74.672'sinde daha önce edinilmiş
(toplam eşit). BR07: kalemlerin %30,1'inde (180.370) satış fiyatı güncel liste fiyatından farklı.
`data_loader` rolünün yükleme sonrası INSERT ve TEMPORARY yetkisi yok.
