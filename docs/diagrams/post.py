import re, sys
s = open(sys.argv[1]).read()
# 1) LIBRARY_ENTRY: ilişki varlığı sembolü (kutu içinde eşkenar dörtgen)
m = re.search(r'(<title>LIBRARY_ENTRY</title>\s*<polygon [^>]*points="([^"]+)"[^>]*/>)', s)
pts = [tuple(map(float, p.split(','))) for p in m.group(2).split()]
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
cx, cy = (x0+x1)/2, (y0+y1)/2; hx = (x1-x0)/2-5; hy = (y1-y0)/2-5
dia = f'<polygon fill="#fdf3e1" stroke="#143652" stroke-width="1.3" points="{cx-hx},{cy} {cx},{cy-hy} {cx+hx},{cy} {cx},{cy+hy} {cx-hx},{cy}"/>'
s = s.replace(m.group(1), m.group(1) + dia, 1)
# 2) Kısmi anahtar line_no: kesikli alt çizgi
m = re.search(r'<title>ORDER_ITEM\.line_no</title>\s*<ellipse [^>]*cx="([\d.-]+)"[^>]*/>\s*(<text [^>]*x="([\d.-]+)" y="([\d.-]+)"[^>]*>line_no</text>)', s)
cxl = float(m.group(1)); xt = float(m.group(3)); yt = float(m.group(4))
ul = f'<line x1="{xt}" y1="{yt+2}" x2="{2*cxl-xt}" y2="{yt+2}" stroke="#1f2937" stroke-width="0.9" stroke-dasharray="2.5,1.8"/>'
s = s.replace(m.group(2), m.group(2) + ul, 1)
open(sys.argv[2], 'w').write(s)
