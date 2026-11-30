# Analitik sorgular Q1–Q5 (rapor §8.3)

- **Tanımlar:** `backend/src/main/resources/db/migration/V3__views_and_analytics.sql` (`rpt_q1` … `rpt_q5` view'ları).
- **Sonuçlar:** canlı veritabanı, 30 Kasım 2026, salt okuma. Süreler tek `EXPLAIN (ANALYZE, BUFFERS)` koşusundandır (sıcak önbellek).
- **Doğruluk:** `ReportsIT` (7 test) kontrollü veriyle elle hesaplanmış değerlere karşı PASS (ör. Q1 gelir payı 99,01 / 0,99;
  Q4 %75,00 ve 0,75 saat; Q5 %40,00).
- **Ortak kurallar:** gelir yalnızca `COMPLETED` siparişlerin `order_item.unit_price_paid` değerlerinden hesaplanır;
  hiçbir sorgu `payment_attempt` ile JOIN yapmaz (satış tutarı çift sayılmaz). Aylık gruplama Europe/Istanbul saat dilimine göredir.

| Sorgu | Tablolar (katalogdan doğrulandı) | Yapı | Satır | Süre (ms) |
|---|---|---|---|---|
| Q1 | store_order, order_item, product, publisher (4) | CTE + aylık toplam alt sorgusu, GROUP BY, `DENSE_RANK() OVER (PARTITION BY ay)` | 105 (35 ay × ilk 3) | 618,5 |
| Q2 | store_order, order_item, product, product_genre, genre (5) | tamamlanmış sipariş `IN` alt sorgusu, GROUP BY + `HAVING count(*) >= 25`, `RANK() OVER (PARTITION BY genre)` | 90 (18 tür × ilk 5) | 521,8 |
| Q3 | app_user, store_order, order_item (3) | ortalama harcama alt sorgusu (CTE), GROUP BY + HAVING | 13.587 | 722,5 |
| Q4 | library_entry, base_game, product, play_session (4) | LEFT JOIN, kullanıcı/oyun süre alt sorgusu, GROUP BY + `HAVING count(*) >= 20` | 3.849 | 1.283,4 |
| Q5 | app_user, library_entry, base_game, dlc, product (5) | DLC sahipliği `EXISTS` alt sorgusu, GROUP BY + `HAVING count(*) >= 100` | 408 | 849,0 |

## Q1 — Aylık en yüksek gelirli publisher'lar

Her ay için publisher geliri, aylık toplam içindeki payı ve `DENSE_RANK` ile ilk 3. Son tam ay (Ekim 2026):

| Sıra | Publisher | Adet | Gelir (TRY) | Ay toplamı (TRY) | Pay |
|---|---|---|---|---|---|
| 1 | Mavi Kuş Medya 26 | 889 | 442.743,97 | 16.970.229,31 | %2,61 |
| 2 | Atlas Yayıncılık 135 | 556 | 290.745,41 | 16.970.229,31 | %1,71 |
| 3 | Atlas Games 76 | 474 | 263.231,59 | 16.970.229,31 | %1,55 |

Not: Kasım 2026 kısmi bir aydır (sentetik siparişler 31.10.2026'da bitiyor; yalnızca Istanbul saatine göre Kasım'a taşan
tamamlanmalar ve birkaç demo satın alma). Çapraz kontrol: Q1'in Mart 2026 ay toplamı `v_game_sales_monthly` toplamıyla aynıdır (8.389.882,44).

## Q2 — Tür içinde en çok satanlar

Her türde (genre) satış adedine göre ilk 5 ürün; ≥ 25 satış eşiği. Çok türlü bir ürün her türde ayrı sıralanır,
türlerin toplamları birbirine eklenmez. Tür birincilerinden örnekler:

| Tür | Ürün | Adet | Gelir (TRY) |
|---|---|---|---|
| Yarış | Kırık Labirent #3841 | 6.128 | 834.530,05 |
| Strateji | Kırık Labirent #3841 | 6.128 | 834.530,05 |
| Bulmaca | Derin Orman: Uyanan Çöl #2143 | 4.327 | 784.141,15 |
| Roguelike | Derin Orman: Uyanan Çöl #2143 | 4.327 | 784.141,15 |
| Ritim | Şehir Yolculuğu #3616 | 3.538 | 4.180.508,16 |

## Q3 — Harcaması ortalamanın üzerindeki müşteriler

Tamamlanmış siparişlerde toplam harcaması, müşteri ortalamasını (**5.288,35 TRY**) aşan **13.587** müşteri.
En yüksek oran ortalamanın 16,31 katı. İlk 5 (sentetik kullanıcılar; e-posta gösterilmiyor):

| user_id | Görünen ad | Sipariş | Toplam (TRY) | Ortalamaya oran |
|---|---|---|---|---|
| 11564 | Buse S. | 125 | 86.278,00 | 16,31 |
| 10823 | Mert Ö. | 115 | 86.151,41 | 16,29 |
| 10202 | Pelin V. | 91 | 77.488,67 | 14,65 |
| 1954 | Merve A. | 100 | 71.228,66 | 13,47 |
| 21909 | Ozan Y. | 85 | 64.258,37 | 12,15 |

## Q4 — Satın alınıp az oynanan ana oyunlar

Edinimden en az 30 gün geçmiş sahipler arasında toplam oynama süresi 1 saatin altında olanların oranı (≥ 20 uygun sahip).
**3.849** ana oyun; ortalama düşük oynama oranı %58,34. En yüksek oranlar:

| Ürün | Uygun sahip | < 1 saat | Oran | Ort. saat |
|---|---|---|---|---|
| Liman Efsanesi #203 | 33 | 29 | %87,88 | 0,44 |
| Kristal Şövalye: Sisli Kâşif #991 | 53 | 44 | %83,02 | 0,81 |
| Buzul Şövalye #3719 | 51 | 42 | %82,35 | 0,83 |
| Altın Lejyon #1731 | 21 | 17 | %80,95 | 0,90 |
| Kayıp Çöl: Yitik Muhafız #962 | 21 | 17 | %80,95 | 1,47 |

Not: Q4 `now()` kullandığı için sonuç zamanla değişir (23.11.2026: 3.835 satır; 30.11.2026: 3.849 satır). Raporda ölçüm tarihi belirtilmelidir.

## Q5 — Ana oyundan DLC'ye geçiş

DLC'si olan ve en az 100 aktif sahibi bulunan **408** ana oyunda, sahiplerin ilgili DLC'lerden en az birini alma oranı
(`EXISTS`). Ortalama dönüşüm %41,79. En yüksekler:

| Ana oyun | DLC sayısı | Sahip | DLC alan | Dönüşüm |
|---|---|---|---|---|
| Derin Gezegen Zero #219 | 1 | 167 | 92 | %55,09 |
| Derin Simyacı: Kadim Labirent #3407 | 1 | 149 | 82 | %55,03 |
| Ada Taktikleri #1766 | 1 | 105 | 57 | %54,29 |
| Uyanan Pilot #887 | 1 | 107 | 56 | %52,34 |
| Yasak Yol #1235 | 1 | 101 | 52 | %51,49 |

## Plan gözlemleri (bkz. `docs/PERFORMANS.md`)

- Q1–Q5 geniş toplama sorgularıdır; planlayıcı büyük tablolarda sequential scan + hash join seçer (beklenen davranış).
- Q5'te JIT derleme maliyeti yüksektir: 23.11 ölçümünde ortanca 831,6 ms (jit=on) / 442,9 ms (jit=off). Ayar değiştirilmedi.
- Q1–Q5 planlarının ham çıktıları: `perf/results/q1_plan.txt` … `q5_plan.txt`.
