# Final raporu — düzenlenebilir kaynak

Özgün 22 sayfalık final PDF'inin düzenlenebilir kaynağı depoda bulunmadığından rapor, o PDF'in 22 sayfasının tamamı esas
alınarak bu klasördeki HTML/CSS kaynağından yeniden üretilir ve `docs/final-review/FINAL_REVIEW.md`'deki düzeltmeleri içerir.

| Yol | İçerik |
|---|---|
| `src/rapor.html` | Rapor metni (Türkçe). `<pre data-file=…>` blokları derleme sırasında migration ve ham çıktı dosyalarından **birebir** doldurulur; `<pre data-verify=…>` bloklarındaki her SQL satırı kaynak dosyada aranır, bulunamazsa derleme durur. |
| `src/rapor.css` | A4 baskı stilleri (sayfa üst/alt bilgisi, yatay diyagram sayfaları, Ek B parçaları) |
| `tools/make_assets.py` | Kırpılmış ekran görüntüleri (`docs/final-evidence/screenshots/`), Şekil 4 (`raw/live_db_row_counts.txt`), Şekil 5 ve indeks tablosu (`index-benchmarks.csv` 30.11 + `perf/results/ozet.json` 23.11 maliyetleri) |
| `tools/build.mjs` | İki geçişli PDF derlemesi (headless Chrome, varsayılan sandbox): 1. geçişte başlıkların sayfaları bulunur, 2. geçişte içindekiler numaralanır ve doğrulanır |
| `tools/build_docx.py` | Düzenleme amaçlı Word sürümü (LibreOffice; görseller gömülü). Biçim PDF ile birebir değildir; resmî teslim dosyası PDF'tir |

```bash
node docs/report/tools/build.mjs          # -> dist/BIL372_OyunPort_Final_Rapor_TESLIM.pdf (+ docs/report/build/build-report.json)
python3 docs/report/tools/build_docx.py   # -> dist-ek/BIL372_OyunPort_Final_Rapor_TESLIM.docx (önce build.mjs)
```

Gereksinimler: Node 22, Google Chrome, Python 3 + Pillow, poppler-utils (`pdftotext`, `pdfinfo`), LibreOffice (yalnızca DOCX).
`docs/report/build/`, `dist/` ve `dist-ek/` derleme çıktılarıdır ve Git'e eklenmez.
