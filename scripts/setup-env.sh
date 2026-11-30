#!/usr/bin/env bash
# OyunPort kurulum: .env dosyasını oluşturur ve JWT_SECRET'ı güvenli rastgele değerle doldurur.
#
#   scripts/setup-env.sh                 .env yoksa şablondan oluştur; JWT_SECRET eksik/yer tutucu ise üret.
#                                        Geçerli bir JWT_SECRET varsa DEĞİŞTİRMEZ.
#   scripts/setup-env.sh --rotate-jwt    JWT_SECRET'ı yenile (önceki tüm oturum token'ları geçersiz olur).
#   scripts/setup-env.sh --db-passwords  YALNIZCA yeni (boş volume) kurulumda: DB rol parolalarını da üret.
#
# Üretilen değerler ekrana, loglara veya Git'e yazılmaz. .env izni 600'dür ve .gitignore içindedir.
# Ortam değişkeni ENV_FILE ile farklı bir dosya hedeflenebilir (ör. izole test ortamı).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ENV_FILE="${ENV_FILE:-.env}"
TEMPLATE=".env.example"

ROTATE=0
DB_PASSWORDS=0
for arg in "$@"; do
  case "$arg" in
    --rotate-jwt) ROTATE=1 ;;
    --db-passwords) DB_PASSWORDS=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "Bilinmeyen seçenek: $arg" >&2; exit 2 ;;
  esac
done

# 48 rastgele bayt -> 64 karakter base64url (= işaretsiz); kabuk ve sed için güvenli karakterler.
random_secret() {
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -base64 48 | tr -d '\n=' | tr '+/' '-_'
  else
    head -c 48 /dev/urandom | base64 | tr -d '\n=' | tr '+/' '-_'
  fi
}

# KEY=VALUE satırını güncelle ya da ekle (değer yalnızca dosyaya yazılır).
set_var() {
  local key="$1" value="$2" tmp
  tmp="$(mktemp "${ENV_FILE}.XXXXXX")"
  chmod 600 "$tmp"
  if grep -qE "^#?[[:space:]]*${key}=" "$ENV_FILE"; then
    awk -v k="$key" -v v="$value" '
      $0 ~ "^#?[[:space:]]*" k "=" { if (!done) { print k "=" v; done = 1 } ; next }
      { print }' "$ENV_FILE" > "$tmp"
  else
    cat "$ENV_FILE" > "$tmp"
    printf '%s=%s\n' "$key" "$value" >> "$tmp"
  fi
  mv "$tmp" "$ENV_FILE"
}

current_jwt() {
  grep -E '^JWT_SECRET=' "$ENV_FILE" | tail -1 | cut -d= -f2- || true
}

umask 077
if [ ! -f "$ENV_FILE" ]; then
  cp "$TEMPLATE" "$ENV_FILE"
  echo "Oluşturuldu: $ENV_FILE (şablon: $TEMPLATE)"
fi
chmod 600 "$ENV_FILE"

jwt="$(current_jwt)"
needs_jwt=0
if [ "$ROTATE" = 1 ] || [ -z "$jwt" ] || [ "${#jwt}" -lt 32 ] \
   || printf '%s' "$jwt" | grep -qiE 'change[-_ ]?me|placeholder|<|>|oyunport-dev-jwt-secret'; then
  needs_jwt=1
fi
if [ "$needs_jwt" = 1 ]; then
  set_var JWT_SECRET "$(random_secret)"
  if [ "$ROTATE" = 1 ]; then
    echo "JWT_SECRET yenilendi (değer gösterilmez). Önceki tüm oturum token'ları geçersizdir; kullanıcılar yeniden giriş yapmalı."
  else
    echo "JWT_SECRET üretildi (64 karakter, değer gösterilmez)."
  fi
  echo "Etkinleştirmek için backend'i yeniden başlatın: docker compose up -d --build"
else
  echo "Geçerli bir JWT_SECRET zaten var; değiştirilmedi (yenilemek için --rotate-jwt)."
fi

if [ "$DB_PASSWORDS" = 1 ]; then
  project="${COMPOSE_PROJECT_NAME:-oyunport}"
  if docker volume inspect "${project}_pgdata" >/dev/null 2>&1; then
    echo "HATA: '${project}_pgdata' volume'u mevcut. Mevcut veritabanında roller eski parolalarla oluşturulduğu için" >&2
    echo "DB parolaları değiştirilmedi (değiştirmek bağlantıları bozar)." >&2
    exit 3
  fi
  for k in POSTGRES_SUPERUSER_PASSWORD DB_ADMIN_PASSWORD APP_CUSTOMER_DB_PASSWORD APP_ADMIN_DB_PASSWORD \
           REPORTING_DB_PASSWORD DATA_LOADER_DB_PASSWORD; do
    set_var "$k" "$(random_secret)"
  done
  echo "DB rol parolaları üretildi (değerler gösterilmez). Yalnızca ilk 'docker compose up' öncesinde geçerlidir."
fi
