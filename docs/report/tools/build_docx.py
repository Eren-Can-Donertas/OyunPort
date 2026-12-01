#!/usr/bin/env python3
"""Düzenlenebilir Word sürümü: docs/report/build/rapor.html (build.mjs çıktısı) -> DOCX (LibreOffice).

Önce `node docs/report/tools/build.mjs` çalıştırılmalıdır. Bu betik:
  * tüm görselleri data: URI olarak gömer (DOCX'te dış dosya bağlantısı/yerel yol kalmaz),
  * Ek B'deki CSS ile kırpılmış diyagram parçalarını çıkarır (Word karşılığı yok; PDF'de bulunur),
  * içindekiler sayfa numaralarını kaldırır (Word sayfalaması PDF'den farklıdır),
  * LibreOffice ile DOCX'e çevirir; geçici LibreOffice profili kullanır.
Kullanım: python3 docs/report/tools/build_docx.py [çıktı.docx]
"""
import base64
import mimetypes
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "docs/report/build"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist-ek/BIL372_OyunPort_Final_Rapor_TESLIM.docx"

html = (BUILD / "rapor.html").read_text(encoding="utf-8")


def natural_size(p):
    """Görselin en-boy oranı için doğal boyutu (PNG başlığı veya SVG viewBox)."""
    if p.suffix == ".png":
        with open(p, "rb") as f:
            head = f.read(24)
        return struct.unpack(">II", head[16:24])
    vb = re.search(r'viewBox="([^"]+)"', p.read_text(encoding="utf-8")[:2000]).group(1).split()
    return float(vb[2]), float(vb[3])


def embed(m):
    """<img ... src=... style="width:NNmm"> -> gömülü data URI + açık width/height (LibreOffice CSS boyutunu yok sayar).
    EER/şema diyagramlarında Word uyumluluğu için aynı dizindeki PNG kullanılır."""
    tag = m.group(0)
    src = re.search(r'src="([^"]+)"', tag).group(1)
    p = (BUILD / src).resolve()
    if p.name in ("eer.svg", "schema.svg"):
        p = p.with_suffix(".png")
    mw = re.search(r"width:\s*([\d.]+)mm", tag)
    w_mm = min(float(mw.group(1)) if mw else 170.0, 170.0)  # Word sürümü dikey A4 (kenar boşlukları içinde)
    nw, nh = natural_size(p)
    w_px = round(w_mm * 96 / 25.4)
    h_px = round(w_px * nh / nw)
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    data = base64.b64encode(p.read_bytes()).decode()
    alt = re.search(r'alt="([^"]*)"', tag)
    return f'<img src="data:{mime};base64,{data}" width="{w_px}" height="{h_px}" alt="{alt.group(1) if alt else ""}">'


# Ek B parçalarını çıkar ve yerine not koy
start = html.index('<section class="tilepage">')
end = html.rindex("</section>") + len("</section>")
html = html[:start] + ('<p><i>Ek B parçaları (Şekil B1–B6) yalnızca PDF sürümündedir; Word sürümünde Şekil 1 ve Şekil 2 '
                       'tam boyutludur ve yakınlaştırılabilir.</i></p>') + html[end:]
# İçindekiler sayfa numaraları
html = re.sub(r'<span class="dots"></span><span class="p">\d+</span>', "", html)
# Not kutuları: LibreOffice div kenarlığını satır satır uygular; tek hücreli tabloya çevir
html = re.sub(r'<div class="note( warn)?">([\s\S]*?)</div>',
              lambda m: f'<table border="1" cellpadding="6" width="100%"><tr><td>{m.group(2)}</td></tr></table>', html)
# Görselleri göm (açık boyutlarla)
html = re.sub(r'<img [^>]*src="[^"]+\.(?:png|svg)"[^>]*>', embed, html)
if re.search(r'src="(?!data:)', html):
    raise SystemExit("gömülmemiş görsel kaldı")

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    shutil.copy(BUILD / "rapor.css", td / "rapor.css")
    src = td / "BIL372_OyunPort_Final_Rapor_TESLIM.html"
    src.write_text(html, encoding="utf-8")
    profile = td / "lo-profile"
    subprocess.run(["soffice", f"-env:UserInstallation=file://{profile}", "--headless",
                    "--infilter=HTML (StarWriter)", "--convert-to", "docx:MS Word 2007 XML", "--outdir", str(td), str(src)],
                   check=True, capture_output=True, timeout=300)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(td / "BIL372_OyunPort_Final_Rapor_TESLIM.docx", OUT)
print(OUT.relative_to(ROOT), OUT.stat().st_size, "bayt")
