# Diyagram kaynakları (final rapor Şekil 1 ve Şekil 2)

Graphviz ile üretilir; çıktılar `docs/final-evidence/` altındadır (`eer.svg/png`, `schema.svg/png`).

| Dosya | Açıklama |
|---|---|
| `eer.py` | Chen/Elmasri gösterimli EER diyagramı (öznitelikler, zayıf varlık, tanımlayıcı ilişki, ilişki varlığı, total katılım, `d` özelleşmesi) için DOT üretir |
| `big_pins.json` | EER düğüm konumları (inç × 72); kesişmeleri önlemek için elle ayarlanmıştır |
| `post.py` | SVG son işleme: `LIBRARY_ENTRY` ilişki varlığı sembolü ve `line_no` kısmi anahtar kesikli alt çizgisi |
| `schema.py` | İlişkisel şema diyagramını doğrudan `V1__core_schema.sql`'den (tablolar, PK/FK/UQ, ON DELETE) üretir |

```bash
cd docs/diagrams
python3 eer.py neato big_pins.json > /tmp/eer.dot && neato -n -Tsvg /tmp/eer.dot -o /tmp/eer_raw.svg
python3 post.py /tmp/eer_raw.svg ../final-evidence/eer.svg
python3 schema.py /tmp/schema.dot && dot -Tsvg /tmp/schema.dot -o ../final-evidence/schema.svg
rsvg-convert -z 3 -b white ../final-evidence/eer.svg -o ../final-evidence/eer.png
rsvg-convert -z 3 -b white ../final-evidence/schema.svg -o ../final-evidence/schema.png
```

Doğrulama (canlı veritabanı kataloğuna karşı, salt okunur; tablo/sütun/FK/CASCADE eşleşmesi, EER öğeleri, boyut ve SHA-256):

```bash
python3 docs/diagrams/verify_against_db.py > docs/final-evidence/raw/diagram_render_verification.txt
```
