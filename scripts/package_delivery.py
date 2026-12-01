#!/usr/bin/env python3
"""Teslim paketlerini üretir: dist/ altında tam olarak 3 dosya.

  dist/BIL372_OyunPort_Final_Rapor_TESLIM.pdf   (önceden: node docs/report/tools/build.mjs)
  dist/BIL372_OyunPort_Kaynak_Kod_TESLIM.zip     HEAD commit'inde Git'in izlediği dosyalar (çalışma ağacı temiz olmalı)
  dist/BIL372_OyunPort_Kanit_TESLIM.zip          docs/final-evidence ve ilgili kanıt/belge/SQL dosyaları

Hariç: .env (yalnızca .env.example dahil), gizli değerler, dökümler, node_modules, target, datagen/out CSV'leri ve ZIP'ler.
İzlenen dosyalarda commit edilmemiş değişiklik varsa paket oluşturulmaz (ALLOW_DIRTY=1 ile yalnızca deneme amaçlı aşılabilir).
docs/BIL372_OyunPort_Final_Rapor.pdf ile dist/ altındaki teslim PDF'i bayt bayt aynı olmalıdır.
Paketlemeden önce metin dosyaları taranır; eşleşme olursa paket oluşturulmaz.
Gerçek JWT_SECRET değeri yalnızca karşılaştırma için okunur, hiçbir yere yazdırılmaz.
Kullanım: python3 scripts/package_delivery.py
"""
import hashlib
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PDF = DIST / "BIL372_OyunPort_Final_Rapor_TESLIM.pdf"
SRC_ZIP = DIST / "BIL372_OyunPort_Kaynak_Kod_TESLIM.zip"
EVD_ZIP = DIST / "BIL372_OyunPort_Kanit_TESLIM.zip"

EXCLUDE_EXACT = {
    "BIL372_OyunPort_Final_Rapor_Yusuf_Eren.pdf",    # düzeltme öncesi 22 sayfalık rapor (eski kök kopya)
    "BIL372_final_evidence.zip",                      # 30.11 tarihli eski kanıt paketi
}
REPO_PDF = "docs/BIL372_OyunPort_Final_Rapor.pdf"
EXCLUDE_RE = re.compile(r"(^|/)(\.env($|\.(?!example$))|node_modules/|target/|dist/|dist-ek/|__pycache__/)|"
                        r"^datagen/out/(?!\.gitkeep$)|^docs/report/build/|\.(zip|dump|backup|sql\.gz|pyc)$")

EVIDENCE_DIRS = ["docs/final-evidence/", "docs/diagrams/", "docs/kanit/", "perf/", "backend/src/main/resources/db/migration/",
                 "datagen/sql/"]
EVIDENCE_FILES = ["README.md", "docs/final-review/FINAL_REVIEW.md", "docs/final-audit.md", "docs/IZLENEBILIRLIK.md",
                  "docs/TASARIM_NOTLARI.md", "docs/SEMA.md", "docs/NORMALIZASYON.md", "docs/PERFORMANS.md",
                  "docs/TEST_SONUCLARI.md", "docs/ILERLEME.md"]


def git_files():
    """HEAD'de izlenen dosyalar (temiz ağaçta çalışma ağacındaki içerik HEAD ile aynıdır)."""
    out = subprocess.run(["git", "ls-tree", "-r", "-z", "--name-only", "HEAD"], cwd=ROOT,
                         capture_output=True, check=True).stdout.decode()
    files = sorted({f for f in out.split("\0") if f and (ROOT / f).is_file()})
    return [f for f in files if f not in EXCLUDE_EXACT and not EXCLUDE_RE.search(f)]


def secret_patterns():
    pats = [
        ("JWT token", re.compile(rb"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
        ("ev dizini yolu", re.compile(re.escape(str(Path.home()).encode()) + rb"(/|$)")),
        ("özel anahtar", re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
        ("kişisel e-posta", re.compile(rb"[A-Za-z0-9._%+-]+@(etu\.edu\.tr|gmail\.com|hotmail\.com|outlook\.com)")),
    ]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            v = v.strip().strip('"').strip("'")
            if k.strip() and len(v) >= 12 and not v.startswith("CHANGE_ME"):
                pats.append((f".env değeri ({k.strip()})", re.compile(re.escape(v.encode()))))
    return pats


def scan(files, extra=()):
    pats = secret_patterns() + list(extra)
    hits = []
    for f in files:
        data = (ROOT / f).read_bytes()
        if b"\0" in data[:4096]:
            continue  # ikili dosya (PNG, PDF, JAR …)
        for name, rx in pats:
            if rx.search(data):
                hits.append(f"{f}: {name}")
    return hits


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_zip(path, prefix, files, note):
    sums = "\n".join(f"{sha256(ROOT / f)}  {f}" for f in files) + "\n"
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            z.write(ROOT / f, f"{prefix}/{f}")
        z.writestr(f"{prefix}/SHA256SUMS.txt", sums)
        z.writestr(f"{prefix}/PAKET_NOTU.txt", note)
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f"{path.name}: bozuk üye {bad}")
        return len(z.namelist())


def main():
    if not PDF.exists():
        raise SystemExit("Önce PDF'i derleyin: node docs/report/tools/build.mjs")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True,
                           text=True).stdout.strip() != ""
    if dirty and os.environ.get("ALLOW_DIRTY") != "1":
        raise SystemExit("İzlenen dosyalarda commit edilmemiş değişiklik var; önce commit edin (deneme için ALLOW_DIRTY=1).")
    if sha256(ROOT / REPO_PDF) != sha256(PDF):
        raise SystemExit(f"{REPO_PDF} ile {PDF.relative_to(ROOT)} farklı; önce teslim PDF'ini depoya kopyalayıp commit edin.")
    src = git_files()
    evd = [f for f in src if f in EVIDENCE_FILES or any(f.startswith(d) for d in EVIDENCE_DIRS)]
    missing = [f for f in EVIDENCE_FILES if f not in evd]
    if missing:
        raise SystemExit(f"kanıt dosyası eksik: {missing}")
    # Eski yayımlanmış varsayılan JWT anahtarı kaynak kodda engelleme listesi olarak bulunur (JwtSecretPolicy); kanıtta olmamalı.
    old_default = ("eski varsayılan JWT anahtarı", re.compile(rb"oyunport-dev-jwt-secret-change-me"))
    hits = scan(src) + [h for h in scan(evd, [old_default]) if "eski varsayılan" in h]
    if hits:
        print("GİZLİ BİLGİ TARAMASI BAŞARISIZ:", *hits, sep="\n  ")
        sys.exit(1)
    state = f"main @ {head}" + (" + commit edilmemiş değişiklikler (ALLOW_DIRTY)" if dirty else "")
    n1 = write_zip(SRC_ZIP, "OyunPort", src,
                   f"OyunPort kaynak kodu — {state}.\nBu commit'te Git'in izlediği dosyalar.\n"
                   "Hariç: .env, gizli değerler, veritabanı dökümleri, node_modules, target, datagen/out CSV'leri ve ZIP'ler. "
                   "Final rapor: docs/BIL372_OyunPort_Final_Rapor.pdf (kaynağı docs/report/). Kurulum: README.md.\n")
    n2 = write_zip(EVD_ZIP, "OyunPort_Kanit", evd,
                   f"OyunPort kanıt paketi — {state}.\nDizin: docs/final-evidence/evidence-manifest.md (SHA-256 listesi).\n"
                   "Gizli değer, .env, veritabanı dökümü ve sentetik veri CSV'si içermez.\n")
    print(f"tarama: {len(src)} kaynak dosyası, {len(evd)} kanıt dosyası — eşleşme yok")
    print(f"kaynak ZIP: {len(src)} dosya (+2 not) → {n1} üye; kanıt ZIP: {len(evd)} dosya (+2 not) → {n2} üye")
    extra = sorted(p.name for p in DIST.iterdir() if p not in (PDF, SRC_ZIP, EVD_ZIP))
    if extra:
        raise SystemExit(f"dist/ içinde beklenmeyen dosyalar: {extra}")
    print("\ndist/ (3 dosya):")
    for p in (PDF, SRC_ZIP, EVD_ZIP):
        print(f"  {p.relative_to(ROOT)}  {p.stat().st_size} bayt  SHA-256 {sha256(p)}")


if __name__ == "__main__":
    main()
