#!/usr/bin/env python3
"""Final raporun türetilmiş varlıklarını üretir (docs/report/build/assets/).

Girdi yalnızca depodaki kanıt dosyalarıdır; hiçbir sayı elle yazılmaz:
  * docs/final-evidence/screenshots/*.png      -> kırpılmış ekran görüntüleri (PIL)
  * docs/final-evidence/raw/live_db_row_counts.txt -> Şekil 4 (SVG)
  * docs/final-evidence/index-benchmarks.csv (30.11 satırları) -> Şekil 5 (SVG) ve indeks tablosu (HTML parçası)
  * perf/results/ozet.json (23.11)              -> indeks tablosundaki plan maliyeti (kök düğüm cost)

Kullanım: python3 docs/report/tools/make_assets.py
"""
import csv
import html
import json
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
EVID = ROOT / "docs/final-evidence"
OUT = ROOT / "docs/report/build/assets"
SHOTS = OUT / "shots"
OUT.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------- biçim
def tr_num(value, decimals):
    """Türkçe biçim: binlik '.', ondalık ','. Yarım yukarı yuvarlama."""
    d = Decimal(str(value)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    sign = "-" if d < 0 else ""
    d = abs(d)
    whole, _, frac = f"{d:f}".partition(".")
    groups = []
    while len(whole) > 3:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    groups.insert(0, whole)
    s = ".".join(groups)
    return sign + s + ("," + frac if decimals > 0 else "")


def ms_fmt(v):
    v = float(v)
    if v >= 10:
        return tr_num(v, 1)
    return tr_num(v, 2)


def esc(s):
    return html.escape(str(s), quote=True)


# ----------------------------------------------------------------- 1) ekran görüntüleri
# (kaynak, hedef, kırpma kutusu (sol, üst, sağ, alt) piksel). Uygulama içeriği x≈80–1286 aralığındadır;
# kenar boşlukları ve boş alt bölge atılır, ölçek değiştirilmez (yalnızca kırpma).
CROPS = [
    ("01_magaza_katalog.png", "fig06_katalog.png", (80, 0, 1286, 1000)),
    ("02_urun_detay_ana_oyun.png", "fig07_urun_detay.png", (80, 0, 1286, 1262)),
    ("05_odeme_basarisiz_failed.png", "fig08_odeme_failed.png", (80, 0, 1286, 770)),
    ("06_odeme_yeniden_deneme_basarili.png", "fig09_odeme_success.png", (80, 0, 1286, 610)),
    ("08_kutuphanem.png", "fig10_kutuphane.png", (80, 0, 1286, 860)),
    ("12_musteri_admin_yetkisiz.png", "fig11_yetkisiz.png", (80, 0, 1286, 290)),
    ("13_admin_katalog.png", "fig12_admin_katalog.png", (80, 0, 1286, 960)),
    ("15_admin_rapor_q5_explain.png", "fig13_admin_q5.png", (410, 490, 1270, 1190)),
    ("15_admin_rapor_q5_explain.png", "fig14_admin_explain.png", (410, 1190, 1270, 1840)),
]
crop_log = []
for src, dst, box in CROPS:
    im = Image.open(EVID / "screenshots" / src).convert("RGB")
    w, h = im.size
    l, t, r, b = box
    assert 0 <= l < r <= w and 0 <= t < b <= h, (src, box, im.size)
    im.crop(box).save(SHOTS / dst, optimize=True)
    crop_log.append(f"{dst}: {src} {w}x{h} -> kırpma {box} = {r - l}x{b - t}")
(OUT / "crops.txt").write_text("\n".join(crop_log) + "\n", encoding="utf-8")

# ----------------------------------------------------------------- ortak SVG stilleri
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
BLUE_LIGHT = "#84b9f3"   # sıralı mavi rampa, adım 250
BLUE = "#257de0"         # kategorik 1 / adım 450
BLUE_DARK = "#1757ac"    # adım 600
ORANGE = "#f47230"       # kategorik 2 (doğrulandı: validate_palette.js #257de0,#f47230 -> PASS)
FONT = "font-family:'DejaVu Sans',sans-serif"


def svg_open(w, h, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}" style="{FONT}">\n'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n')


# ----------------------------------------------------------------- 2) Şekil 4: satır sayıları
counts = {}
for line in (EVID / "raw/live_db_row_counts.txt").read_text(encoding="utf-8").splitlines():
    if "|" in line:
        k, v = line.split("|")
        counts[k.strip()] = int(v)
TABLES = ["play_session", "order_item", "library_entry", "payment_attempt", "store_order",
          "wishlist", "review", "app_user"]
rows = sorted(((t, counts[t]) for t in TABLES), key=lambda x: -x[1])
W, LBL, RPAD, TOP, ROWH = 900, 175, 90, 44, 34
H = TOP + ROWH * len(rows) + 46
xmax = 1_100_000
px = lambda v: LBL + (W - LBL - RPAD) * v / xmax
s = [svg_open(W, H, "Canlı veritabanı ana tablo satır sayıları")]
for tick in range(0, 1_000_001, 200_000):
    x = px(tick)
    s.append(f'<line x1="{x:.1f}" y1="{TOP - 8}" x2="{x:.1f}" y2="{H - 40}" stroke="{GRID}" stroke-width="1"/>')
    lab = "0" if tick == 0 else (tr_num(tick / 1000, 0) + " bin" if tick < 1_000_000 else "1 milyon")
    s.append(f'<text x="{x:.1f}" y="{H - 22}" font-size="13" fill="{INK2}" text-anchor="middle">{lab}</text>')
s.append(f'<line x1="{px(0):.1f}" y1="{TOP - 8}" x2="{px(0):.1f}" y2="{H - 40}" stroke="{AXIS}" stroke-width="1.5"/>')
s.append(f'<text x="{(px(0) + px(1_000_000)) / 2:.1f}" y="{H - 4}" font-size="13" fill="{INK2}" text-anchor="middle">satır sayısı</text>')
labels = []
for i, (t, v) in enumerate(rows):
    y = TOP + i * ROWH
    is_main = t == "store_order"
    color = BLUE_DARK if is_main else BLUE_LIGHT
    bw = px(v) - px(0)
    s.append(f'<path d="M{px(0):.1f},{y + 5} h{bw - 4:.1f} a4,4 0 0 1 4,4 v{ROWH - 18} a4,4 0 0 1 -4,4 h{-(bw - 4):.1f} z" fill="{color}"/>')
    name = t.upper()
    weight = "700" if is_main else "400"
    s.append(f'<text x="{LBL - 10}" y="{y + ROWH / 2 + 3}" font-size="14" font-weight="{weight}" fill="{INK}" text-anchor="end">{name}</text>')
    labels.append(f'<text x="{px(v) + 8:.1f}" y="{y + ROWH / 2 + 3}" font-size="14" font-weight="{weight}" fill="{INK}" '
                  f'stroke="#ffffff" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{tr_num(v, 0)}</text>')
# 250.000 hedef çizgisi (yalnızca STORE_ORDER için tanımlı)
xt = px(250_000)
s.append(f'<line x1="{xt:.1f}" y1="{TOP - 14}" x2="{xt:.1f}" y2="{H - 40}" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="6 4"/>')
s.append(f'<text x="{xt + 6:.1f}" y="{TOP - 18}" font-size="13" fill="{INK}">STORE_ORDER için hedef: en az 250.000 satır</text>')
s.extend(labels)  # değer etiketleri hedef çizgisinin üstünde, beyaz halka ile
s.append("</svg>\n")
(OUT / "fig04_satir_sayilari.svg").write_text("\n".join(s), encoding="utf-8")

# ----------------------------------------------------------------- 3) indeks deneyleri
bench = [r for r in csv.DictReader(open(EVID / "index-benchmarks.csv", encoding="utf-8"))
         if r["olcum_tarihi"] == "2026-11-30"]
ozet = json.load(open(ROOT / "perf/results/ozet.json", encoding="utf-8"))
META = {  # deney -> (kısa kod, iş yükü etiketi, tarama değişimi özeti (CSV plan sütunlarından))
    "ix1_user_order_history": ("IX1", "Sipariş geçmişi (son 20)", "store_order: Parallel Seq Scan → Index Scan"),
    "ix2_period_completed_sales": ("IX2", "Haftalık gelir (rpc=4)",
                                   "store_order: Parallel Seq → Index Only; order_item: Index → Parallel Seq"),
    "ix2r_period_sales_rpc11": ("IX2*", "Haftalık gelir (rpc=1,1)",
                                "store_order: Parallel Seq → Index Only; order_item: Index Scan (aynı)"),
    "ix3_product_sales": ("IX3", "Tek ürün satışları", "order_item: Parallel Seq Scan → Bitmap Index/Heap Scan"),
    "ix4_user_playtime": ("IX4", "Kullanıcı oynama süresi", "play_session: Parallel Seq Scan → Bitmap Index/Heap Scan"),
    "ix4b_q4_low_playtime": ("IX4b", "Geniş Q4 raporu", "Seq Scan → Index Only + Index Scan"),
    "ix5_publisher_catalog": ("IX5", "Publisher kataloğu", "product: Seq Scan → Bitmap Index/Heap Scan"),
    "ix5b_q1_monthly_publishers": ("IX5b", "Geniş Q1 raporu", "Değişmedi (geniş tarama)"),
}
data = []
for r in bench:
    code, label, scan = META[r["deney"]]
    oz = ozet[r["deney"]]
    data.append(dict(
        key=r["deney"], code=code, label=label, scan=scan,
        before=float(r["indekssiz_ortanca_ms"]), after=float(r["indeksli_ortanca_ms"]),
        ratio=Decimal(r["oran_indekssiz_bolu_indeksli"]),
        hit_b=int(r["shared_hit_indekssiz"]), hit_a=int(r["shared_hit_indeksli"]),
        cost_b=oz["without"]["top_cost"], cost_a=oz["with"]["top_cost"],
    ))
data.sort(key=lambda d: -d["ratio"])

# indeks tablosu (HTML parçası)
t = ['<table class="ix-table"><thead><tr><th>ID</th><th>İş yükü</th><th class="num">Süre (ms)<br>önce → sonra</th>'
     '<th class="num">Hızlanma</th><th class="num">shared hit<br>önce → sonra</th>'
     '<th class="num">Maliyet (cost, 23.11)<br>önce → sonra</th><th>Tarama türü değişimi</th></tr></thead><tbody>']
for d in sorted(data, key=lambda d: ["IX1", "IX2", "IX2*", "IX3", "IX4", "IX4b", "IX5", "IX5b"].index(d["code"])):
    cls = ' class="slow"' if d["ratio"] < 1 else ""
    t.append(f'<tr{cls}><td><code>{esc(d["code"])}</code></td><td>{esc(d["label"])}</td>'
             f'<td class="num">{ms_fmt(d["before"])} → {ms_fmt(d["after"])}</td>'
             f'<td class="num"><b>{tr_num(d["ratio"], 2)}×</b></td>'
             f'<td class="num">{tr_num(d["hit_b"], 0)} → {tr_num(d["hit_a"], 0)}</td>'
             f'<td class="num">{tr_num(d["cost_b"], 0)} → {tr_num(d["cost_a"], 0)}</td>'
             f'<td class="small">{esc(d["scan"])}</td></tr>')
t.append("</tbody></table>")
(OUT / "ix_table.html").write_text("\n".join(t) + "\n", encoding="utf-8")

# Şekil 5a: dumbbell (öncesi → sonrası, log ölçek)
W, LBL, VAL, TOP, ROWH = 900, 255, 150, 58, 30
H5 = TOP + ROWH * len(data) + 44
lo, hi = math.log10(0.05), math.log10(3000)
X0, X1 = LBL, W - VAL
lx = lambda v: X0 + (X1 - X0) * (math.log10(v) - lo) / (hi - lo)
s = [svg_open(W, H5, "İndeks deneyleri: ortanca süre, indekssiz ve indeksli")]
s.append(f'<text x="0" y="18" font-size="15" font-weight="700" fill="{INK}">a) Ortanca süre: indekssiz → indeksli (ms, logaritmik ölçek)</text>')
# lejant (ayrı satır, veriyle çakışmaz)
s.append(f'<circle cx="8" cy="38" r="6" fill="{BLUE_LIGHT}"/><text x="20" y="43" font-size="13" fill="{INK}">İndekssiz (önce)</text>')
s.append(f'<circle cx="160" cy="38" r="6" fill="{BLUE_DARK}"/><text x="172" y="43" font-size="13" fill="{INK}">İndeksli (sonra)</text>')
s.append(f'<text x="{W}" y="43" font-size="13" fill="{INK2}" text-anchor="end">önce → sonra (ms)</text>')
for tick, lab in [(0.1, "0,1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1.000")]:
    x = lx(tick)
    s.append(f'<line x1="{x:.1f}" y1="{TOP - 4}" x2="{x:.1f}" y2="{H5 - 38}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'<text x="{x:.1f}" y="{H5 - 20}" font-size="13" fill="{INK2}" text-anchor="middle">{lab}</text>')
s.append(f'<text x="{(X0 + X1) / 2:.1f}" y="{H5 - 3}" font-size="13" fill="{INK2}" text-anchor="middle">ortanca süre (ms)</text>')
for i, d in enumerate(data):
    y = TOP + i * ROWH + ROWH / 2
    xb, xa = lx(d["before"]), lx(d["after"])
    s.append(f'<text x="{LBL - 12}" y="{y + 5}" font-size="13.5" fill="{INK}" text-anchor="end">'
             f'<tspan font-weight="700">{esc(d["code"])}</tspan> · {esc(d["label"])}</text>')
    s.append(f'<line x1="{min(xa, xb):.1f}" y1="{y}" x2="{max(xa, xb):.1f}" y2="{y}" stroke="{AXIS}" stroke-width="2"/>')
    s.append(f'<circle cx="{xb:.1f}" cy="{y}" r="7" fill="{BLUE_LIGHT}" stroke="#ffffff" stroke-width="2"/>')
    s.append(f'<circle cx="{xa:.1f}" cy="{y}" r="7" fill="{BLUE_DARK}" stroke="#ffffff" stroke-width="2"/>')
    s.append(f'<text x="{W}" y="{y + 5}" font-size="13" fill="{INK}" text-anchor="end">'
             f'{ms_fmt(d["before"])} → {ms_fmt(d["after"])}</text>')
s.append("</svg>\n")
(OUT / "fig05a_sureler.svg").write_text("\n".join(s), encoding="utf-8")

# Şekil 5b: hızlanma oranı, 1× çizgisinden sapan çubuklar (log ölçek)
lo, hi = math.log10(0.5), math.log10(500)
X0, X1 = LBL, W - 40
lx = lambda v: X0 + (X1 - X0) * (math.log10(v) - lo) / (hi - lo)
s = [svg_open(W, H5, "İndeks deneyleri: hızlanma oranı")]
s.append(f'<text x="0" y="18" font-size="15" font-weight="700" fill="{INK}">b) Hızlanma oranı = indekssiz / indeksli ortanca süre (logaritmik ölçek; 1× = değişim yok)</text>')
s.append(f'<rect x="2" y="32" width="12" height="12" rx="2" fill="{BLUE}"/><text x="20" y="43" font-size="13" fill="{INK}">Hızlandı (&gt; 1×)</text>')
s.append(f'<rect x="160" y="32" width="12" height="12" rx="2" fill="{ORANGE}"/><text x="178" y="43" font-size="13" fill="{INK}">Yavaşladı (&lt; 1×)</text>')
for tick, lab in [(0.5, "0,5×"), (1, "1×"), (10, "10×"), (100, "100×")]:
    x = lx(tick)
    s.append(f'<line x1="{x:.1f}" y1="{TOP - 4}" x2="{x:.1f}" y2="{H5 - 38}" stroke="{GRID}" stroke-width="1"/>')
    s.append(f'<text x="{x:.1f}" y="{H5 - 20}" font-size="13" fill="{INK2}" text-anchor="middle">{lab}</text>')
x1 = lx(1)
for i, d in enumerate(data):
    y = TOP + i * ROWH
    r = float(d["ratio"])
    xr = lx(r)
    color = BLUE if r >= 1 else ORANGE
    s.append(f'<text x="{LBL - 12}" y="{y + ROWH / 2 + 5}" font-size="13.5" fill="{INK}" text-anchor="end">'
             f'<tspan font-weight="700">{esc(d["code"])}</tspan> · {esc(d["label"])}</text>')
    bx, bw = (x1, xr - x1) if r >= 1 else (xr, x1 - xr)
    s.append(f'<rect x="{bx:.1f}" y="{y + 6}" width="{max(bw, 1.5):.1f}" height="{ROWH - 12}" rx="3" fill="{color}"/>')
    lab = tr_num(d["ratio"], 2) + "×"
    if r >= 1:
        s.append(f'<text x="{xr + 7:.1f}" y="{y + ROWH / 2 + 5}" font-size="13.5" font-weight="700" fill="{INK}">{lab}</text>')
    else:
        s.append(f'<text x="{x1 + 7:.1f}" y="{y + ROWH / 2 + 5}" font-size="13.5" font-weight="700" fill="{INK}">{lab} (yavaşladı)</text>')
s.append(f'<line x1="{x1:.1f}" y1="{TOP - 4}" x2="{x1:.1f}" y2="{H5 - 38}" stroke="{INK2}" stroke-width="1.5"/>')
s.append(f'<text x="{(X0 + X1) / 2:.1f}" y="{H5 - 3}" font-size="13" fill="{INK2}" text-anchor="middle">hızlanma oranı (×)</text>')
s.append("</svg>\n")
(OUT / "fig05b_hizlanma.svg").write_text("\n".join(s), encoding="utf-8")

print("varlıklar:", OUT.relative_to(ROOT))
for line in crop_log:
    print("  ", line)
