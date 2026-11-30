-- =====================================================================
-- OyunPort — Demo: indekslerin sorgu planına ve maliyetine etkisi
--
-- Her blokta önce İNDEKSLİ plan gösterilir; ardından indeks bir transaction
-- içinde DROP edilip aynı sorgu İNDEKSSİZ çalıştırılır ve ROLLBACK ile indeks
-- geri gelir (PostgreSQL'de DDL transactional'dır; kalıcı değişiklik olmaz).
-- Parametreler perf/results/params.txt ile aynıdır.
--
-- Çalıştırma (db_admin = indekslerin sahibi):
--   docker compose exec -T -e PGPASSWORD="$DB_ADMIN_PASSWORD" db \
--     psql -X -h localhost -U db_admin -d oyunport -f - < perf/demo_index_effect.sql
--
-- Not: DROP INDEX tablo üzerinde kısa süreli ACCESS EXCLUSIVE kilit alır;
-- yalnızca demo/test ortamında çalıştırın.
-- =====================================================================
\set ON_ERROR_STOP on
\pset pager off
\set uid 11564
\set pid 3325

\echo
\echo '################ IX1: Kullanıcı sipariş geçmişi (son 20 sipariş) ################'
\echo '---- İNDEKSLİ (ix_store_order_user_created) ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT so.order_id, so.status, so.created_at, so.completed_at
  FROM store_order so
 WHERE so.user_id = :uid
 ORDER BY so.created_at DESC
 LIMIT 20;

BEGIN;
DROP INDEX ix_store_order_user_created;
\echo '---- İNDEKSSİZ ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT so.order_id, so.status, so.created_at, so.completed_at
  FROM store_order so
 WHERE so.user_id = :uid
 ORDER BY so.created_at DESC
 LIMIT 20;
ROLLBACK;

\echo
\echo '################ IX3: Tek ürünün tamamlanmış satışları (3 tablo JOIN) ################'
\echo '---- İNDEKSLİ (ix_order_item_product_order) ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT p.product_id, p.title, count(*) AS adet, sum(oi.unit_price_paid) AS gelir
  FROM order_item oi
  JOIN store_order so ON so.order_id = oi.order_id AND so.status = 'COMPLETED'
  JOIN product p      ON p.product_id = oi.product_id
 WHERE oi.product_id = :pid
 GROUP BY p.product_id, p.title;

BEGIN;
DROP INDEX ix_order_item_product_order;
\echo '---- İNDEKSSİZ ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT p.product_id, p.title, count(*) AS adet, sum(oi.unit_price_paid) AS gelir
  FROM order_item oi
  JOIN store_order so ON so.order_id = oi.order_id AND so.status = 'COMPLETED'
  JOIN product p      ON p.product_id = oi.product_id
 WHERE oi.product_id = :pid
 GROUP BY p.product_id, p.title;
ROLLBACK;

\echo
\echo '################ IX4: Kullanıcının oyun başına oynama süresi ################'
\echo '---- İNDEKSLİ (ix_play_session_library_started) ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT le.product_id, count(ps.session_id) AS oturum,
       sum(ps.ended_at - ps.started_at) AS toplam_sure, max(ps.started_at) AS son_oturum
  FROM library_entry le
  JOIN play_session ps ON ps.library_id = le.library_id
 WHERE le.user_id = :uid
 GROUP BY le.product_id;

BEGIN;
DROP INDEX ix_play_session_library_started;
\echo '---- İNDEKSSİZ ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING)
SELECT le.product_id, count(ps.session_id) AS oturum,
       sum(ps.ended_at - ps.started_at) AS toplam_sure, max(ps.started_at) AS son_oturum
  FROM library_entry le
  JOIN play_session ps ON ps.library_id = le.library_id
 WHERE le.user_id = :uid
 GROUP BY le.product_id;
ROLLBACK;

\echo
\echo '################ Karmaşık sorgu: Q4 raporu (geniş tarama, indeks etkisi sınırlı) ################'
\echo '---- İNDEKSLİ ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING) SELECT * FROM rpt_q4_low_playtime_games;

BEGIN;
DROP INDEX ix_play_session_library_started;
\echo '---- İNDEKSSİZ ----'
EXPLAIN (ANALYZE, BUFFERS, COSTS, TIMING) SELECT * FROM rpt_q4_low_playtime_games;
ROLLBACK;

\echo
\echo '---- Kontrol: 5 deney indeksi yerinde mi? (5 satır beklenir) ----'
SELECT indexname FROM pg_indexes
 WHERE indexname IN ('ix_store_order_user_created', 'ix_store_order_completed', 'ix_order_item_product_order',
                     'ix_play_session_library_started', 'ix_product_publisher_release')
 ORDER BY 1;
