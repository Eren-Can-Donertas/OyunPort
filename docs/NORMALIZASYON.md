# Normalizasyon analizi (rapor §5.1–5.2'nin final hâli; final raporu Bölüm 4.2)

Her tablo için aday anahtarlar (CK), önemsiz olmayan fonksiyonel bağımlılıklar (FD) ve normal form.
Tanım: bir şema, önemsiz olmayan her X → Y bağımlılığında X bir süper anahtarsa BCNF'dir; X süper anahtar değilse
ancak Y asal (bir aday anahtarın parçası) ise 3NF'dir.
Bütün tablolar 1NF'dir (çok değerli developer/genre bilgisi ayrı bağlantı tablolarındadır; dizi/liste sütunu yoktur).

## Bağımlılığın kaynağı

Bir bağımlılığın FD olarak kabul edilip edilmediği kaynağına göre ayrılmıştır:

1. **Veritabanının zorladığı kural** — PK, UNIQUE, CHECK, FK veya trigger her yazma işleminde garanti eder. FD olarak
   kabul edilir ve normal form sınıflandırmasına katılır.
2. **Yalnızca uygulamanın uyduğu kural** — servis kodu ve veri üreticisi kurala uygun yazar, ancak veritabanı aykırı bir
   yazmayı engellemez. FD olarak varsayıldığında sonucun ne olacağı ayrıca belirtilir.
3. **Veri özelliği** — mevcut veride gözlenir; tek başına FD kanıtı değildir.

Sonuç: **16 tablo BCNF'dedir.** LIBRARY_ENTRY ve PAYMENT_ATTEMPT'te bilinçli olarak tutulan fazlalıklar vardır
(aşağıda). Şema bu analiz için değiştirilmemiştir.

| Tablo | Aday anahtarlar | Önemsiz olmayan FD'ler | NF | Not |
|---|---|---|---|---|
| APP_USER | {user_id}, {email} | user_id → email, display_name, password_hash, created_at, is_active; email → user_id, … | BCNF | Her iki belirleyici aday anahtar. |
| APP_ROLE | {role_id}, {role_name} | role_id → role_name; role_name → role_id | BCNF | |
| USER_ROLE | {user_id, role_id} | — (tüm-anahtar) | BCNF | |
| PUBLISHER | {publisher_id} | publisher_id → name, country | BCNF | name aday anahtar değildir (raporda UQ yok, Ç12). |
| DEVELOPER | {developer_id} | developer_id → name, country | BCNF | |
| GENRE | {genre_id}, {name} | genre_id → name; name → genre_id | BCNF | |
| PRODUCT | {product_id} | product_id → publisher_id, title, description, list_price, release_date, is_active | BCNF | 3NF gereği publisher adı kopyalanmaz; alt tür sütunu (product_type) yoktur, üyelikten türetilir. |
| BASE_GAME | {product_id} | product_id → minimum_requirements | BCNF | Subclass; PK aynı zamanda PRODUCT FK'si. |
| DLC | {product_id} | product_id → base_game_id, content_summary | BCNF | |
| PRODUCT_GENRE | {product_id, genre_id} | — | BCNF | M:N CLASSIFIED_AS. |
| PRODUCT_DEVELOPER | {product_id, developer_id} | — | BCNF | M:N DEVELOPS. |
| WISHLIST | {user_id, product_id} | user_id, product_id → added_at | BCNF | |
| STORE_ORDER | {order_id}, {checkout_key} | order_id → user_id, status, created_at, completed_at, checkout_key; checkout_key → order_id, … | BCNF | Sipariş toplamı saklanmaz (`v_order_summary`). status → completed_at bir FD değildir (durum değeri tarih değerini belirlemez; yalnızca NULL olup olmadığını CHECK sınırlar). |
| ORDER_ITEM | {order_id, line_no}, {order_id, product_id} | (order_id, line_no) → product_id, unit_price_paid; (order_id, product_id) → line_no, unit_price_paid | BCNF | 2NF: product_id'ye kısmi bağımlı title/list_price tutulmaz. product_id → unit_price_paid bir FD **değildir** (BR07: tarihsel fiyat). |
| PAYMENT_ATTEMPT | {payment_id}, {request_key} | payment_id → order_id, amount, status, attempted_at, request_key; request_key → payment_id, … ; *order_id → amount yalnızca uygulama kuralı* | **BCNF (yalnızca zorlanan FD'lere göre); kural FD sayılırsa 2NF** | Bkz. "PAYMENT_ATTEMPT.amount". |
| LIBRARY_ENTRY | {library_id}, {user_id, product_id}, {order_id, line_no}, {order_id, product_id}¹ | library_id → …; diğer aday anahtarlar → library_id; **order_id → user_id** (trigger ile zorlanır) | **3NF (BCNF değil)** | Bkz. "LIBRARY_ENTRY". acquired_at kuralı FD sayılırsa 2NF de sağlanmaz. |
| PLAY_SESSION | {session_id} | session_id → library_id, started_at, ended_at | BCNF | Toplam süre saklanmaz (`v_library_playtime`). |
| REVIEW | {user_id, base_game_id} | (user_id, base_game_id) → rating, comment, created_at, updated_at | BCNF | Kullanıcı-oyun başına tek yorum. |

¹ Ayrıca bildirilmemiştir; `UNIQUE(order_id, line_no)`, ORDER_ITEM'daki `UNIQUE(order_id, product_id)` ve
`library_entry_source`'un ürün eşitliği denetiminden çıkar (canlı veride tekrar eden çift: 0).

## Bilinçli fazlalıklar

Sayımlar canlı veritabanında salt okunur oturumda alınmıştır (1 Aralık 2026):
`docs/final-evidence/raw/normalization_fd_checks_live.txt`.

### LIBRARY_ENTRY: `order_id → user_id`

- **Veritabanı kısıtı: var.** `library_entry_source` (DEFERRABLE INITIALLY DEFERRED, INSERT) kaydın `user_id`'sini kaynak
  siparişin sahibiyle karşılaştırır; `library_entry_immutable` kaydın, `store_order_state` siparişin `user_id`'sinin
  değiştirilmesini engeller.
- **Veri:** aynı siparişte farklı kullanıcı 0; başka bir kayıtla aynı `order_id`'yi paylaşan kayıt 431.408 (`order_id`
  süper anahtar değildir).
- **Normal form etkisi:** belirleyici süper anahtar olmadığından **BCNF ihlali**; `user_id` asal olduğundan 3NF korunur.
- **Neden tutuldu:** BR02 tekil sahiplik kuralı bildirimsel `UNIQUE(user_id, product_id)` ile korunur; REVIEW'un sahiplik
  FK'si `fk_review_ownership (user_id, base_game_id) → library_entry (user_id, product_id)` tanımlanabilir; RLS politikası
  `library_entry_customer_own` (`user_id = app_current_user_id()`) JOIN gerektirmez. Ayrıştırma bu kısıtları tablolar arası
  trigger denetimine dönüştürürdü.

### LIBRARY_ENTRY: `acquired_at = store_order.completed_at`

- **Veritabanı kısıtı: yok.** Hiçbir CHECK veya trigger iki sütunu karşılaştırmaz.
- **Uygulama kuralı:** T2 aynı transaction'da iki sütuna da `now()` yazar (PostgreSQL'de transaction başlangıç zamanı);
  `datagen/generate.py` de eşit değer üretir.
- **Veri:** 539.420 / 539.420 kayıt eşit; aynı siparişte farklı `acquired_at` 0.
- **Normal form etkisi:** zorlanan bir FD olmadığı için sınıflandırmaya katılmamıştır. Kural FD sayılırsa
  `order_id → acquired_at`, asal olmayan `acquired_at`'in aday anahtar `(order_id, line_no)`'nun bir parçasına kısmi
  bağımlılığı olur (2NF ihlali).
- **Neden tutuldu:** edinim anı kavramsal modelde sahiplik ilişkisinin (OWNS / LIBRARY_ENTRY) özniteliğidir; Q4 ve kütüphane
  ekranı STORE_ORDER'a JOIN yapmadan okur.

### PAYMENT_ATTEMPT.amount (`order_id → amount`, amount = Σ unit_price_paid)

- **Veritabanı kısıtı: kısmen.** `payment_attempt_guard` yalnızca INSERT anında tutarı o anki kalem toplamıyla karşılaştırır
  ve kaydın değiştirilmesini/silinmesini engeller. `order_item_guard` PENDING siparişte kalem eklemeye/silmeye izin
  verdiğinden, iki deneme arasında kalemler değişirse aynı siparişin denemeleri farklı tutar taşıyabilir; FD veritabanınca
  garanti edilmez.
- **Uygulama kuralı:** kalemler yalnızca T1'de eklenir; sipariş kalemlerini sonradan değiştiren API yoktur.
- **Veri:** birden çok denemesi olan 53.943 siparişin 0'ında farklı tutar; kalem toplamından farklı deneme 0.
- **Normal form etkisi:** zorlanan FD'lere göre BCNF. Kural FD sayılırsa `payment_id → order_id → amount` geçişli
  bağımlılıktır (`order_id` süper anahtar değil, `amount` asal değil) → 3NF/BCNF ihlali; tablo 2NF'dedir.
- **Neden tutuldu:** ara rapor §4.4'e göre `amount` "ilgili denemenin tutarı"dır: her denemede tahsil edilmek istenen
  tutarın değiştirilemeyen denetim izi (audit snapshot). Tutarın kalemlerden yeniden hesaplanması bu izi kaybettirir (Ç4).

### Tutarlılık

Fazlalıklar trigger'larla tutarlı tutulur (`library_entry_source`, `library_entry_immutable`, `store_order_state`,
`payment_attempt_guard`); `SchemaConstraintsIT.libraryEntrySourceConsistency` ve `datagen/sql/30_validate.sql`
("kütüphane kullanıcı/ürün kaynak kalemle tutarsız", "ödeme tutarı kalem toplamından farklı": 0 ihlal) ile sınanır.

## Türetilmiş değerler

Sipariş toplamı (`v_order_summary`), aylık satış (`v_game_sales_monthly`) ve toplam oynama süresi
(`v_library_playtime`) saklanmaz; view'larla hesaplanır. Böylece güncelleme anomalisi oluşmaz.
