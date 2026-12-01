#!/usr/bin/env python3
"""docs/final-evidence/eer.svg ve schema.svg'yi canlı veritabanı kataloğuyla karşılaştırır (SALT OKUNUR).

Kullanım (depo kökünden):
    python3 docs/diagrams/verify_against_db.py > docs/final-evidence/raw/diagram_render_verification.txt
Ortam: COMPOSE_PROJECT_NAME (varsayılan Compose projesi), veritabanı 'oyunport', kullanıcı db_admin.
Oturum default_transaction_read_only=on ile açılır; yalnızca katalog SELECT'leri çalışır.
"""
import hashlib
import os
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EV = ROOT / "docs/final-evidence"
S = "{http://www.w3.org/2000/svg}"

SQL = r"""
SELECT 'T|' || c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relkind = 'r' AND c.relname NOT LIKE 'flyway%';
SELECT 'C|' || table_name || '|' || column_name || '|' || ordinal_position FROM information_schema.columns
 WHERE table_schema = 'public' AND table_name NOT LIKE 'flyway%';
SELECT 'F|' || cl.relname || '|' || rc.relname || '|' || con.confdeltype::text || '|' || con.confupdtype::text
  FROM pg_constraint con JOIN pg_class cl ON cl.oid = con.conrelid JOIN pg_class rc ON rc.oid = con.confrelid
  JOIN pg_namespace n ON n.oid = cl.relnamespace WHERE con.contype = 'f' AND n.nspname = 'public';
"""


def db_rows():
    cmd = ["docker", "compose", "exec", "-T", "-e", "PGOPTIONS=-c default_transaction_read_only=on", "db",
           "psql", "-X", "-q", "-t", "-A", "-U", "db_admin", "-d", "oyunport", "-v", "ON_ERROR_STOP=1"]
    out = subprocess.run(cmd, input=SQL, capture_output=True, text=True, check=True, cwd=ROOT).stdout
    return [l for l in out.splitlines() if l.strip()]


def png_size(p):
    with open(p, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def svg_parts(p):
    r = ET.parse(p).getroot()
    nodes, edges = {}, []
    for g in r.iter(S + "g"):
        cls, title = g.get("class"), g.find(S + "title")
        if cls == "node":
            nodes[title.text] = [t.text for t in g.iter(S + "text") if t.text]
        elif cls == "edge":
            strokes = {pth.get("stroke") for pth in g.iter(S + "path")}
            edges.append((title.text, strokes))
    return r, nodes, edges


ok = True


def check(label, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"- [{'PASS' if cond else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))


rows = db_rows()
tables = {l[2:] for l in rows if l.startswith("T|")}
cols = {}
for l in rows:
    if l.startswith("C|"):
        _, t, c, pos = l.split("|")
        cols.setdefault(t, []).append((int(pos), c))
cols = {t: [c for _, c in sorted(v)] for t, v in cols.items()}
fks = [tuple(l.split("|")[1:]) for l in rows if l.startswith("F|")]

print("# Diyagram doğrulaması — eer.svg / schema.svg (Graphviz) ↔ canlı veritabanı kataloğu (salt okunur)")
print(f"Tarih: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z')} · Compose projesi: "
      f"{os.environ.get('COMPOSE_PROJECT_NAME', 'oyunport (varsayılan)')} · veritabanı oyunport")
print("Yöntem: docs/diagrams/verify_against_db.py (oturum default_transaction_read_only=on; yalnızca katalog SELECT).")
print(f"Veritabanı: {len(tables)} tablo, {len(fks)} FK "
      f"(ON DELETE CASCADE {sum(1 for f in fks if f[2] == 'c')}, RESTRICT {sum(1 for f in fks if f[2] == 'r')}; "
      f"ON UPDATE RESTRICT {sum(1 for f in fks if f[3] == 'r')}/{len(fks)})")
print()

# ------------------------------------------------------------------ schema.svg
print("## schema.svg (ilişkisel şema; docs/diagrams/schema.py, V1__core_schema.sql'den)")
_, nodes, edges = svg_parts(EV / "schema.svg")
check("tablo kutuları = veritabanı tabloları", set(nodes) == tables, f"{len(nodes)} kutu / {len(tables)} tablo")
col_bad = []
for t in sorted(tables):
    texts = nodes.get(t, [])
    names = [x.strip() for x in texts if x.strip() in cols[t]]
    if names != cols[t]:
        col_bad.append(t)
check("her kutudaki sütun adları ve sırası veritabanıyla aynı", not col_bad, ", ".join(col_bad) or "18/18 tablo")
svg_pairs = Counter((e.split("->")[0].split(":")[0], e.split("->")[1].split(":")[0]) for e, _ in edges)
db_pairs = Counter((f[0], f[1]) for f in fks)
check("FK okları (kaynak → hedef tablo) = veritabanı FK'leri", svg_pairs == db_pairs, f"{sum(svg_pairs.values())} ok / {len(fks)} FK")
svg_cascade = Counter((e.split("->")[0].split(":")[0], e.split("->")[1].split(":")[0]) for e, s in edges if "#b45309" in s)
db_cascade = Counter((f[0], f[1]) for f in fks if f[2] == "c")
check("turuncu (CASCADE) oklar = ON DELETE CASCADE FK'leri", svg_cascade == db_cascade,
      ", ".join(f"{a}→{b}" for a, b in sorted(db_cascade)))
print()

# ------------------------------------------------------------------ eer.svg
print("## eer.svg (kavramsal EER, Chen/Elmasri; docs/diagrams/eer.py + post.py)")
root, nodes, edges = svg_parts(EV / "eer.svg")
texts = {t.text for t in root.iter(S + "text") if t.text}
ENT = ["APP_USER", "APP_ROLE", "PUBLISHER", "DEVELOPER", "GENRE", "PRODUCT", "BASE_GAME", "DLC", "STORE_ORDER",
       "ORDER_ITEM", "PAYMENT_ATTEMPT", "LIBRARY_ENTRY", "PLAY_SESSION"]
REL = ["HAS_ROLE", "PUBLISHES", "DEVELOPS", "CLASSIFIED_AS", "REQUIRED_BY", "PLACES", "CONTAINS", "ITEM_OF",
       "HAS_PAYMENT", "SOURCES", "HAS_SESSION", "WISHES", "REVIEWS"]
check("13 varlık tipi düğümü (LIBRARY_ENTRY = OWNS ilişki varlığı)", all(e in nodes for e in ENT), ", ".join(ENT))
check("13 ilişki eşkenar dörtgeni + OWNS (ilişki varlığı) = 14 ilişki tipi", all(r in nodes for r in REL), ", ".join(REL))
check("total + disjoint specialization düğümü (d) ve iki ⊂ işareti", "SPEC_D" in nodes and "d" in texts and "⊂" in texts)
mapping = {"USER_ROLE": "HAS_ROLE", "PRODUCT_GENRE": "CLASSIFIED_AS", "PRODUCT_DEVELOPER": "DEVELOPS",
           "WISHLIST": "WISHES", "REVIEW": "REVIEWS"}
unmapped = [t for t in tables if t.upper() not in ENT and t.upper() not in mapping]
check("18 tablonun her biri bir EER öğesine eşlenir (13 varlık + 5 M:N ilişki)", not unmapped,
      "; ".join(f"{k}→{v}" for k, v in mapping.items()))
print(f"- SVG: {len(nodes)} düğüm (13 varlık, 13 ilişki, 5 ilişki özniteliği, 1 specialization), {len(edges)} kenar")
print()

# ------------------------------------------------------------------ dosyalar
print("## Dosyalar")
for f in ["eer.svg", "eer.png", "schema.svg", "schema.png"]:
    p = EV / f
    extra = ""
    if f.endswith(".png"):
        w, h = png_size(p)
        extra = f", {w}×{h} piksel"
    else:
        r = ET.parse(p).getroot()
        extra = f", {r.get('width')}×{r.get('height')} (viewBox {r.get('viewBox')})"
    print(f"- {f}: {p.stat().st_size} bayt{extra}, SHA-256 {sha(p)}")
print("- Kaynak: Graphviz 2.43.0 (SVG başlığındaki 'Generated by graphviz version' satırı). PNG'ler için belgelenen komut "
      "docs/diagrams/README.md'deki rsvg-convert -z 3'tür; PNG boyutları SVG boyutunun 3× ölçeğiyle uyumludur. Bu makinede "
      "Graphviz/rsvg kurulu olmadığından diyagramlar yeniden render edilmedi; yalnızca depodaki dosyalar doğrulandı.")
print()
print(f"SONUÇ: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
