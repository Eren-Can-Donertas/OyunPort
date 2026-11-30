# Geliştirme ve çalışma ortamı

Değerler 30 Kasım 2026'da çalışan sistemden okunmuştur (konteyner içi komutlar ve jar içeriği).

## Ana makine

| Öğe | Sürüm |
|---|---|
| İşletim sistemi | Linux 7.0.0-43-generic (x86_64) |
| Donanım | 16 çekirdek, 15 GB RAM, NVMe disk |
| Docker / Compose | Docker 29.7.1 · Docker Compose v5.4.0 |
| Python | 3.12.3 (yalnızca standart kütüphane: veri üretimi, test ve özet betikleri) |
| Node.js | 22.23.2 (yalnızca isteğe bağlı yerel geliştirme; derleme Docker içinde) |
| Java / Maven | Ana makinede gerekmez; derleme ve testler `maven:3.9-eclipse-temurin-21` konteynerinde (`scripts/mvn.sh`) |
| Google Chrome | yalnızca ekran görüntüsü betiği için (isteğe bağlı) |

## Servisler (Docker Compose `oyunport`)

| Servis | İmaj | Çalışan sürüm |
|---|---|---|
| db | `postgres:16-alpine` | PostgreSQL 16.14; `shm_size: 1gb`, `shared_buffers=256MB`, `work_mem=16MB` |
| backend | çok aşamalı: `maven:3.9-eclipse-temurin-21` → `eclipse-temurin:21-jre-alpine` | OpenJDK 21.0.13.1 LTS |
| web | çok aşamalı: `node:22-alpine` → `nginx:1.27-alpine` | nginx 1.27.5 |

## Backend bileşenleri (jar içinden)

Spring Boot 3.5.16 · Spring Framework 6.2.19 (spring-core, spring-jdbc) · Spring Security 6.5.11 · Tomcat 10.1.55 ·
HikariCP 6.3.3 · PostgreSQL JDBC 42.7.11 · Flyway 11.7.2 (+ flyway-database-postgresql) · jjwt 0.12.6 · Jackson 2.21.4.
ORM kullanılmaz; SQL doğrudan JDBC `PreparedStatement` ile çalışır. Test: JUnit 5, AssertJ, Testcontainers 1.21.4.

## Frontend bileşenleri (`frontend/package.json`)

React 18.3.1 · react-dom 18.3.1 · react-router-dom 6.28.0 · TypeScript 5.6.3 · Vite 5.4.11 · @vitejs/plugin-react 4.3.4 ·
Vitest 2.1.8. UI kütüphanesi yok (el yazımı CSS).

## Veritabanı rolleri

`db_admin` (şema sahibi, yalnızca Flyway; CREATEROLE, süper kullanıcı değil) · `app_customer` (müşteri havuzu, RLS) ·
`app_admin` (yönetim havuzu) · `reporting_readonly` · `data_loader` (yalnızca yükleme sırasında yetkili).

## Kurulum komutları (temiz ortam)

```bash
git clone <depo-adresi> && cd <depo>
scripts/setup-env.sh                       # .env oluşturur; JWT_SECRET güvenli rastgele (değer gösterilmez)
docker compose up -d --build               # db -> backend (Flyway V1–V6) -> web
curl http://127.0.0.1:8080/api/health      # status UP, dbRole app_customer / app_admin

python3 datagen/generate.py --scale full   # ≈3,1 M satır CSV (≈16 s, seed 372)
datagen/load.sh                            # COPY + kontrollü batch yükleme + doğrulama (≈130 s)
```

Testler:

```bash
scripts/mvn.sh test                                            # backend (86 test, Testcontainers)
docker run --rm -v "$PWD/frontend":/src:ro node:22-alpine \
  sh -c "cp -r /src /app && cd /app && npm ci && npm test && npm run build"
python3 scripts/e2e_smoke.py --base http://127.0.0.1:8080      # DİKKAT: demo kullanıcı adına sipariş oluşturur
python3 scripts/jwt_security_check.py --base http://127.0.0.1:8080
perf/run_index_experiments.sh && python3 perf/summarize.py     # DİKKAT: indeksleri geçici kaldırır, perf/results'ı yeniler
```

Adresler: uygulama `http://127.0.0.1:8080`, backend `127.0.0.1:8081`, PostgreSQL `127.0.0.1:55433` (yalnızca localhost).

## JWT anahtarı

`JWT_SECRET` zorunludur; varsayılanı yoktur. Tanımsız, kısa, yer tutucu veya depoda yayımlanmış eski değerle backend başlamaz.
Anahtar yenilendiğinde (`scripts/setup-env.sh --rotate-jwt`) önceki oturum token'ları geçersiz olur.
