# 1 Aralık 2026 yeniden koşu çıktıları (final teslim öncesi denetim)

Bu klasör, `docs/final-review/FINAL_REVIEW.md` §2'deki 1 Aralık 2026 koşularının ham çıktılarıdır. Kod: `main @ 45ea07a`
(backend/frontend/migration `3bda16c` ile aynı). Gizli değer içermez (JWT değerleri, `.env`, parolalar yazdırılmadı).

| Dosya | Komut / yöntem | Ortam | Sonuç |
|---|---|---|---|
| `backend_mvn_test.log` | `scripts/mvn.sh test` | Testcontainers PostgreSQL 16 (izole) | 86/86 PASS |
| `frontend_test_build.txt` | `npm ci && npm test && npm run build` (temiz `node:22-alpine`; özet satırlar) | izole | 33/33 PASS, derleme hatasız |
| `e2e_smoke_isolated.txt` | `python3 scripts/e2e_smoke.py --base http://127.0.0.1:18080` | izole `oyunport-audit` yığını | 22/22 PASS |
| `extra_scenarios_isolated.txt` | denetim betiği (18 senaryo; 30.11 ile aynı) | izole `oyunport-audit` yığını | 18/18 PASS |
| `jwt_check_live_admin.txt`, `jwt_check_live_customer.txt`, `jwt_check_live_no_login.txt` | `python3 scripts/jwt_security_check.py` (admin girişi / müşteri girişi / girişsiz) | canlı yığın (yalnızca giriş + GET) | 9/9, 8/8, 6/6 PASS |
| `live_db_validation_read_only.txt` | `datagen/sql/30_validate.sql` | canlı veritabanı, salt okunur | 17/17 OK |
| `live_catalog_checks_read_only.txt` | katalog sayımları ve FD ön kontrolleri | canlı veritabanı, salt okunur | şema sayıları rapordakiyle aynı |
