import re
sql = open(__import__('pathlib').Path(__file__).resolve().parents[2] / 'backend/src/main/resources/db/migration/V1__core_schema.sql').read()
NAVY="#143652"; TEAL="#0f766e"
tables = {}
for m in re.finditer(r'CREATE TABLE (\w+) \((.*?)\n\);', sql, re.S):
    name, body = m.group(1), m.group(2)
    cols, pk, uqs, fks = [], [], [], []
    for line in body.split('\n'):
        l = line.strip().rstrip(',')
        if not l or l.startswith('--'): continue
        cm = re.match(r'(\w+)\s+(BIGINT|INTEGER|SMALLINT|VARCHAR\(\d+\)|TEXT|NUMERIC\(\d+,\d+\)|DATE|BOOLEAN|TIMESTAMPTZ|UUID)', l)
        if cm and not l.startswith('CONSTRAINT'):
            cols.append((cm.group(1), cm.group(2).replace('TIMESTAMPTZ','timestamptz').lower(), 'NOT NULL' in l or 'IDENTITY' in l))
    for c in re.finditer(r'PRIMARY KEY \(([^)]+)\)', body): pk = [x.strip() for x in c.group(1).split(',')]
    for c in re.finditer(r'UNIQUE \(([^)]+)\)', body): uqs.append([x.strip() for x in c.group(1).split(',')])
    for c in re.finditer(r'FOREIGN KEY \(([^)]+)\)\s+REFERENCES (\w+) \(([^)]+)\)\s*ON DELETE (\w+)', body):
        fks.append(([x.strip() for x in c.group(1).split(',')], c.group(2), c.group(4), [x.strip() for x in c.group(3).split(',')]))
    tables[name] = (cols, pk, uqs, fks)
# kısmi UNIQUE indeksler
partial = {'payment_attempt': 'order_id', 'play_session': 'library_id'}
out = ['digraph S {', ' graph [rankdir=LR, splines=true, nodesep=0.25, ranksep=1.1, pad=0.15, fontname="DejaVu Sans"];',
       ' node [shape=plain, fontname="DejaVu Sans", fontsize=10];',
       f' edge [color="{NAVY}", arrowhead=normal, arrowsize=0.6, fontname="DejaVu Sans", fontsize=8.5, fontcolor="{TEAL}"];']
for t, (cols, pk, uqs, fks) in tables.items():
    fkcols = {c for f in fks for c in f[0]}
    uqcols = {c for u in uqs for c in u}
    rows = [f'<TR><TD COLSPAN="3" BGCOLOR="{NAVY}" ALIGN="CENTER"><FONT COLOR="white"><B>{t.upper()}</B></FONT></TD></TR>']
    for i, (c, ty, nn) in enumerate(cols):
        tags = []
        if c in pk: tags.append('PK')
        if c in fkcols: tags.append('FK')
        if c in uqcols: tags.append('UQ')
        if partial.get(t) == c: tags.append('pUQ')
        name = f'<B><U>{c}</U></B>' if c in pk else c
        bg = '#eef3f8' if i % 2 else 'white'
        rows.append(f'<TR><TD PORT="{c}_w" ALIGN="LEFT" BGCOLOR="{bg}">{name}</TD><TD ALIGN="LEFT" BGCOLOR="{bg}"><FONT COLOR="#4b5563">{ty}{"" if nn else " ∅"}</FONT></TD><TD PORT="{c}_e" ALIGN="LEFT" BGCOLOR="{bg}">{(f'<FONT COLOR="{TEAL}"><B>{" ".join(tags)}</B></FONT>') if tags else " "}</TD></TR>')
    out.append(f' "{t}" [label=<<TABLE BORDER="1" COLOR="#94a3b8" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3">{"".join(rows)}</TABLE>>];')
for t, (cols, pk, uqs, fks) in tables.items():
    for fcols, ref, act, refcols in fks:
        style = 'bold' if act == 'CASCADE' else 'solid'
        col = '#b45309' if act == 'CASCADE' else NAVY
        out.append(f' "{t}":"{fcols[0]}_e":e -> "{ref}":"{refcols[0]}_w":w [label="{act if act=="CASCADE" else ""}", color="{col}", style={style}];')
out.append('}')
open(__import__('sys').argv[1] if len(__import__('sys').argv) > 1 else 'schema.dot', 'w').write('\n'.join(out))
print(len(tables), sum(len(v[3]) for v in tables.values()))
