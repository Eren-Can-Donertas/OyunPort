#!/usr/bin/env python3
"""
JWT güvenlik regresyon kontrolü (çalışan bir OyunPort yığınına karşı).

Daha önce depoda yayımlanmış varsayılan JWT anahtarıyla (commit ddee579; artık backend tarafından reddedilir)
sahte token'lar üretir ve backend'in bunları REDDETTİĞİNİ doğrular:
  1. sahte ADMIN token'ı              -> admin uç noktası 401 olmalı
  2. sahte müşteri (impersonation)    -> /api/orders, /api/library, /api/me 401 olmalı
  3. imzasız (alg=none) token         -> 401 olmalı
  4. (isteğe bağlı) anahtar değişmeden önce alınmış meşru token -> 401 olmalı (--old-token-file)
  5. (isteğe bağlı) normal giriş ve yetkili işlem yeni anahtarla çalışmalı (--login)

Gerçek JWT_SECRET bu betikte kullanılmaz ve hiçbir yere yazılmaz.

Kullanım:
  python3 scripts/jwt_security_check.py --base http://127.0.0.1:8080 \
      [--target-user-id 2] [--old-token-file eski.jwt] [--login demo@oyunport.test --password '...']
Çıkış kodu: tüm kontroller PASS ise 0, aksi hâlde 1.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import sys
import time
import urllib.error
import urllib.request

# Depoda yayımlanmış eski varsayılan değer (gizli değildir; kabul edilmemesi gerekir).
OLD_PUBLIC_DEFAULT = "oyunport-dev-jwt-secret-change-me-0123456789"


def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def forge(secret: str | None, sub: str, roles: list[str]) -> str:
    now = int(time.time())
    payload = {"sub": sub, "email": "sahte@ornek.test", "name": "Sahte", "roles": roles, "iat": now, "exp": now + 600}
    if secret is None:
        head = b64(json.dumps({"alg": "none"}).encode())
        return f"{head}.{b64(json.dumps(payload).encode())}."
    head = b64(json.dumps({"alg": "HS256"}).encode())
    body = b64(json.dumps(payload).encode())
    sig = b64(hmac.new(secret.encode(), f"{head}.{body}".encode(), hashlib.sha256).digest())
    return f"{head}.{body}.{sig}"


def request(base: str, method: str, path: str, token: str | None = None, body=None) -> tuple[int, object]:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, (json.loads(raw) if raw else None)
        except json.JSONDecodeError:
            return e.code, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8080")
    ap.add_argument("--target-user-id", default="2", help="kimliğine bürünülmeye çalışılacak kullanıcı (varsayılan: demo müşteri)")
    ap.add_argument("--old-token-file", help="anahtar değişikliğinden önce alınmış meşru token dosyası")
    ap.add_argument("--login", help="yeni anahtarla giriş denenecek e-posta")
    ap.add_argument("--password", help="giriş parolası (--login ile)")
    a = ap.parse_args()

    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        results.append((name, ok, detail))
        print(f"{'PASS' if ok else 'FAIL'} | {name} | {detail}")

    admin = forge(OLD_PUBLIC_DEFAULT, "1", ["ADMIN", "CUSTOMER"])
    s, _ = request(a.base, "GET", "/api/admin/reports/definitions", admin)
    check("Eski varsayılan anahtarla sahte ADMIN token", s == 401, f"GET /api/admin/reports/definitions -> {s} (beklenen 401)")
    s, _ = request(a.base, "GET", "/api/admin/products", admin)
    check("Sahte ADMIN token ile admin katalog", s == 401, f"GET /api/admin/products -> {s} (beklenen 401)")

    imp = forge(OLD_PUBLIC_DEFAULT, a.target_user_id, ["CUSTOMER"])
    for path in ("/api/orders", "/api/library", "/api/me"):
        s, _ = request(a.base, "GET", path, imp)
        check(f"Sahte müşteri token'ı (user_id={a.target_user_id}) {path}", s == 401, f"-> {s} (beklenen 401)")

    s, _ = request(a.base, "GET", "/api/orders", forge(None, a.target_user_id, ["CUSTOMER", "ADMIN"]))
    check("İmzasız (alg=none) token", s == 401, f"GET /api/orders -> {s} (beklenen 401)")

    if a.old_token_file:
        old = open(a.old_token_file, encoding="utf-8").read().strip()
        s, _ = request(a.base, "GET", "/api/library", old)
        check("Anahtar değişikliğinden önce verilmiş meşru token", s == 401, f"GET /api/library -> {s} (beklenen 401; kullanıcı yeniden giriş yapmalı)")

    if a.login:
        s, r = request(a.base, "POST", "/api/auth/login", body={"email": a.login, "password": a.password or ""})
        ok = s == 200 and isinstance(r, dict) and "token" in r
        check("Yeni anahtarla normal giriş", ok, f"POST /api/auth/login -> {s}")
        if ok:
            tok = r["token"]
            s1, _ = request(a.base, "GET", "/api/library", tok)
            s2, _ = request(a.base, "GET", "/api/me", tok)
            check("Yeni token ile yetkili işlem", s1 == 200 and s2 == 200, f"GET /api/library -> {s1}, GET /api/me -> {s2}")
            if "ADMIN" in r.get("user", {}).get("roles", []):
                s3, _ = request(a.base, "GET", "/api/admin/reports/definitions", tok)
                check("Yeni token ile admin işlemi", s3 == 200, f"GET /api/admin/reports/definitions -> {s3}")

    failed = [n for n, ok, _ in results if not ok]
    print(f"\nToplam {len(results)} kontrol: {len(results) - len(failed)} PASS, {len(failed)} FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
