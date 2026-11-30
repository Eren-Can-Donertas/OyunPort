# Değerlendirme demosu rehberi (≈15–20 dakika)

Hesap parolaları `README.md` §2–3'te yazılıdır (yalnızca demo amaçlı). Bu rehberde tekrarlanmaz.
Hesaplar: yönetici `admin@oyunport.local` (ADMIN + CUSTOMER), demo müşteri `demo@oyunport.test`.

## 0. Hazırlık (demodan önce)

```bash
scripts/setup-env.sh                  # .env yoksa oluşturur (JWT_SECRET)
docker compose up -d --build
curl http://127.0.0.1:8080/api/health
```

- Sağlık yanıtında `customerPool.dbRole = app_customer`, `adminPool.dbRole = app_admin` → JDBC havuzları ve DB rolleri.
- Veri yüklü değilse: `python3 datagen/generate.py --scale full && datagen/load.sh` (≈2,5 dk; yalnızca boş veritabanına).
- Tarayıcıda eski bir oturum açıksa, JWT anahtarı değiştiği için yeniden giriş istenir (beklenen davranış).

## 1. Mimari ve veritabanı (2–3 dk)

1. `docker compose ps` → db, backend, web sağlıklı.
2. Veri hacmi: `docker compose exec db psql -U postgres -d oyunport -c "SELECT count(*) FROM store_order"` (≈300.000).
3. `docs/final-evidence/database-statistics.md`: 18 tablo, 22 FK, 22 CHECK, 18 trigger, 12 view, RLS.

## 2. Müşteri akışı (6–8 dk) — demo müşteri ile

| Adım | Ekran | Gösterilecek |
|---|---|---|
| 1 | Mağaza | arama, tür/publisher/fiyat/ürün tipi filtresi, sıralama |
| 2 | Ürün detayı (ana oyun) | sistem gereksinimi, DLC listesi, yorumlar ve ortalama puan |
| 3 | Sepet | sahip olunmayan bir **DLC'yi tek başına** ekle → sunucu doğrulaması `DLC_REQUIRES_BASE_GAME` (BR05) |
| 4 | Sepet | ilgili ana oyunu da ekle → sepet geçerli; "Siparişi oluştur" (T1 → PENDING) |
| 5 | Sipariş/ödeme | simülasyon "Kart reddedildi" → **FAILED** kaydı, sipariş PENDING, kütüphane boş (UC02) |
| 6 | Sipariş/ödeme | "Başarılı" ile yeniden dene → **COMPLETED**; ödeme geçmişi FAILED + SUCCESS (BR09) |
| 7 | Kütüphanem | iki ürün; ana oyunda "Oturumu başlat/bitir"; DLC'de oturum kontrolü yok (BR06) |
| 8 | Ürün detayı | sahip olunan ana oyuna puan + yorum (BR06) |
| 9 | Mağaza | aynı ürünü tekrar sepete ekle → "Sahipsiniz" (BR02) |
| 10 | Admin sayfası (müşteri olarak) | "Yetkiniz yok" (rol bazlı erişim) |

## 3. Yönetici akışı (3–4 dk) — yönetici hesabı ile

1. **Admin Katalog:** yeni tür/publisher; ana oyun ve ona bağlı DLC oluşturma; fiyat güncelleme; pasife alma (BR08, ürün silinmez).
2. **Admin Raporlar:** genel bakış kartları; Q1–Q5'i çalıştır; Q5 için "Sorgu planı (EXPLAIN ANALYZE)".

## 4. Veritabanı düzeyi kanıtlar (2–3 dk, isteğe bağlı)

```bash
# Kısıtlar backend olmadan da geçerli: geçersiz puan (CHECK)
docker compose exec db psql -U postgres -d oyunport -c "BEGIN; INSERT INTO review(user_id, base_game_id, rating) SELECT user_id, product_id, 9 FROM library_entry le JOIN base_game b USING (product_id) LIMIT 1; ROLLBACK;"

# Otomatik testlerin canlı gösterimi (izole test veritabanı; canlı veriyi değiştirmez)
scripts/mvn.sh test -Dtest=CheckoutIT          # T1/T2, rollback, eşzamanlılık, DLC, idempotency (17 test)

# JWT güvenliği: eski yayımlanmış anahtarla sahte ADMIN/müşteri token'ları 401
python3 scripts/jwt_security_check.py --base http://127.0.0.1:8080
```

## 5. Performans (1–2 dk)

`docs/PERFORMANS.md` ve `docs/final-evidence/index-benchmarks.csv`: IX1 ≈230×, IX4 ≈16–23×, IX3 ≈5×;
**IX2 varsayılan ayarlarla yavaşladı (≈0,75×)**, `random_page_cost=1.1` ile ≈1,8–2,0× — planlayıcı maliyet modelinin etkisi.

## Demo sırasında dikkat

- Müşteri akışı canlı veritabanına gerçek sipariş yazar (beklenen). Raporlardaki sayılar bu nedenle birkaç satır artabilir.
- `perf/run_index_experiments.sh` ve `datagen/load.sh` demoda çalıştırılmamalı (indeks düşürür / boş veritabanı ister).
- Ekran görüntüsü yedekleri: `docs/final-evidence/screenshots/` (30.11.2026, düzeltilmiş sürüm, izole yığın).
