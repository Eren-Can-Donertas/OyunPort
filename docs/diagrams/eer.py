# Chen/Elmasri notasyonunda OyunPort EER diyagramı (Graphviz DOT üretir)
import sys
ENG = sys.argv[1] if len(sys.argv) > 1 else "neato"
FONT = "DejaVu Sans"
NAVY = "#143652"; TEAL = "#0f766e"
E_FILL = "#e8eef5"; R_FILL = "#fdf3e1"; A_FILL = "#ffffff"

entities = {
 "APP_USER": [("user_id","k"),("email","k"),"display_name","password_hash","created_at","is_active"],
 "APP_ROLE": [("role_id","k"),("role_name","k")],
 "PUBLISHER": [("publisher_id","k"),"name","country"],
 "DEVELOPER": [("developer_id","k"),"name","country"],
 "GENRE": [("genre_id","k"),("name","k")],
 "PRODUCT": [("product_id","k"),"title","description","list_price","release_date","is_active"],
 "BASE_GAME": ["minimum_requirements"],
 "DLC": ["content_summary"],
 "STORE_ORDER": [("order_id","k"),("checkout_key","k"),"status","created_at","completed_at",("order_total","d")],
 "ORDER_ITEM": [("line_no","p"),"unit_price_paid"],
 "PAYMENT_ATTEMPT": [("payment_id","k"),("request_key","k"),"amount","status","attempted_at"],
 "LIBRARY_ENTRY": [("library_id","k"),"acquired_at"],
 "PLAY_SESSION": [("session_id","k"),"started_at","ended_at"],
}
weak = {"ORDER_ITEM"}
assoc = {"LIBRARY_ENTRY"}
# ilişki: (ad, [(entity, kardinalite, total?)], öznitelikler, identifying?)
rels = [
 ("HAS_ROLE", [("APP_USER","M",False),("APP_ROLE","N",False)], [], False),
 ("PUBLISHES", [("PUBLISHER","1",False),("PRODUCT","N",True)], [], False),
 ("DEVELOPS", [("DEVELOPER","M",False),("PRODUCT","N",True)], [], False),
 ("CLASSIFIED_AS", [("PRODUCT","M",True),("GENRE","N",False)], [], False),
 ("REQUIRED_BY", [("BASE_GAME","1",False),("DLC","N",True)], [], False),
 ("PLACES", [("APP_USER","1",False),("STORE_ORDER","N",True)], [], False),
 ("CONTAINS", [("STORE_ORDER","1",True),("ORDER_ITEM","N",True)], [], True),
 ("ITEM_OF", [("PRODUCT","1",False),("ORDER_ITEM","N",True)], [], False),
 ("HAS_PAYMENT", [("STORE_ORDER","1",False),("PAYMENT_ATTEMPT","N",True)], [], False),
 ("SOURCES", [("ORDER_ITEM","1",False),("LIBRARY_ENTRY","1",True)], [], False),
 ("WISHES", [("APP_USER","M",False),("PRODUCT","N",False)], ["added_at"], False),
 ("REVIEWS", [("APP_USER","M",False),("BASE_GAME","N",False)], ["rating","comment","created_at","updated_at"], False),
 ("HAS_SESSION", [("LIBRARY_ENTRY","1",False),("PLAY_SESSION","N",True)], [], False),
]
# OWNS: LIBRARY_ENTRY ilişki varlığı (associative entity) -> APP_USER (M) ve PRODUCT (N)
assoc_links = [("LIBRARY_ENTRY","APP_USER","M"),("LIBRARY_ENTRY","PRODUCT","N")]

pos = {}
if len(sys.argv) > 2:
    import json; pos = json.load(open(sys.argv[2]))

out = []
w = out.append
w('graph EER {')
w(f' graph [layout={ENG}, overlap=false, splines=true, inputscale=1, sep="+6", esep="+3", outputorder=edgesfirst, pad=0.2, fontname="{FONT}"];')
w(f' node [fontname="{FONT}", fontsize=11, color="{NAVY}", penwidth=1.3];')
w(f' edge [color="{NAVY}", penwidth=1.1, fontname="{FONT}", fontsize=15, fontcolor="{TEAL}"];')
def P(n):
    return (f', pos="{pos[n][0]/72:.2f},{pos[n][1]/72:.2f}!"') if n in pos else ''
for e, attrs in entities.items():
    shape = "box"; per = 2 if e in weak else 1
    lab = e if e not in assoc else e  # ilişki varlığı: kutu + iç eşkenar dörtgen (SVG'de eklenecek)
    extra = ', width=3.0, height=1.05' if e in assoc else ', width=1.7, height=0.55'
    w(f' "{e}" [shape={shape}, style="filled,bold", fillcolor="{E_FILL}", peripheries={per}, label="{lab}", fontsize=16{extra}{P(e)}];')
    for i, a in enumerate(attrs):
        name, kind = (a if isinstance(a, tuple) else (a, ""))
        nid = f"{e}.{name}"
        if kind == "k": lab = f'<<U>{name}</U>>'
        elif kind == "p": lab = f'<{name}>'  # kısmi anahtar: kesikli alt çizgi SVG'de eklenecek
        else: lab = f'"{name}"'
        style = 'dashed' if kind == "d" else 'solid'
        w(f' "{nid}" [shape=ellipse, label={lab}, style="{style},filled", fillcolor="{A_FILL}", fontsize=13.5, margin="0.03,0.01", height=0.32, class="attr-{kind or "n"}"{P(nid)}];')
        w(f' "{e}" -- "{nid}" [len=0.9];')
for name, parts, attrs, ident in rels:
    per = 2 if ident else 1
    w(f' "{name}" [shape=diamond, style=filled, fillcolor="{R_FILL}", peripheries={per}, label="{name}", fontsize=13, height=0.8, width=2.2{P(name)}];')
    for ent, card, total in parts:
        col = f'"{NAVY}:white:{NAVY}"' if total else f'"{NAVY}"'
        w(f' "{name}" -- "{ent}" [color={col}, label="{card}", len=1.6];')
    for a in attrs:
        nid = f"{name}.{a}"
        w(f' "{nid}" [shape=ellipse, label="{a}", style=filled, fillcolor="{A_FILL}", fontsize=13.5, margin="0.03,0.01", height=0.32{P(nid)}];')
        w(f' "{name}" -- "{nid}" [len=0.9];')
for le, ent, card in assoc_links:
    w(f' "{le}" -- "{ent}" [label="{card}", len=1.8];')
# total + disjoint specialization
w(f' "SPEC_D" [shape=circle, label="d", width=0.45, fixedsize=true, style=filled, fillcolor=white, fontsize=16{P("SPEC_D")}];')
w(f' "PRODUCT" -- "SPEC_D" [color="{NAVY}:white:{NAVY}", len=0.9];')
w(f' "SPEC_D" -- "BASE_GAME" [label="⊂", fontsize=18, fontcolor="{NAVY}", len=1.2];')
w(f' "SPEC_D" -- "DLC" [label="⊂", fontsize=18, fontcolor="{NAVY}", len=1.2];')
w('}')
print("\n".join(out))
