"""Liste degli incantesimi per classe (Vol. 2) → sorgenti/incantesimi.json
Uso: python3 sorgenti/parse_incantesimi.py
Fonte: sorgenti/docx/Vol. 2 - Classi 2.5.9.docx (le 15 «Lista degli Incantesimi da …»).
Le colonne si mappano con gridSpan (decisione D18 del 14/10/2026): una cella d'intestazione vuota non sfasa i livelli.
Arcanista usa la lista dello Stregone, Oracolo quella del Sacerdote.
Prezzi e LI delle pergamene: colonna dello Stregone (B2, sezione Pergamene del Manuale dei Tesori v2.7.1)."""
import re, json, os, sys, zipfile
from lxml import etree

R = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(R, 'docx', 'Vol. 2 - Classi 2.5.9.docx')
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
body = etree.fromstring(zipfile.ZipFile(SRC).read('word/document.xml')).find(W + 'body')
ptext = lambda p: ''.join(t.text or '' for t in p.iter(W + 't'))
span = lambda tc: int(tc.find(W + 'tcPr/' + W + 'gridSpan').get(W + 'val')) if tc.find(W + 'tcPr/' + W + 'gridSpan') is not None else 1

classi, dich, cur = {}, {}, None
for el in body:
    if el.tag == W + 'p':
        t = ptext(el).strip()
        m = re.match(r"Lista degli Incantesimi d(?:a|el|ell'|ello|i)\s*(.+)$", t)
        if m and len(t) < 60:
            cur = m.group(1).strip(); cur = cur[0].upper() + cur[1:]
            classi[cur] = {}
        continue
    if el.tag != W + 'tbl' or cur is None:
        continue
    rows = el.findall(W + 'tr')
    h = rows[0].findall(W + 'tc')
    if len(rows) != 2 or not h or 'incantesimi disponibili' not in ptext(h[0]):
        continue
    cols, col = [], 0
    for c in rows[1].findall(W + 'tc'):
        cols.append((col, c)); col += span(c)
    col = 0
    for c in h:
        sp, txt = span(c), ptext(c)
        m = re.match(r'\s*Livello (\d)\s*\((\d+)', txt)
        if m:
            lv = int(m.group(1)); dich[(cur, lv)] = int(m.group(2))
            L = classi[cur].setdefault(lv, {})
            for cc, b in cols:
                if not (col <= cc < col + sp):
                    continue
                for p in b.findall(W + 'p'):
                    line = re.sub(r'\s+', ' ', ptext(p)).strip()
                    if not line:
                        continue
                    mm = re.match(r'(\d+)\.\s*(.+)', line)
                    if not mm:
                        sys.exit(f'riga non riconosciuta: {cur} {lv} {line!r}')
                    if int(mm.group(1)) in L:
                        sys.exit(f'numero doppio: {cur} {lv} {line!r}')
                    L[int(mm.group(1))] = mm.group(2).strip()
        elif txt.strip():
            sys.exit(f'intestazione non riconosciuta: {cur} {txt!r}')
        col += sp

avvisi, tot, out = [], 0, {}
for c, L in classi.items():
    out[c] = {}
    for lv in sorted(L):
        x = L[lv]
        if sorted(x) != list(range(1, len(x) + 1)):
            sys.exit(f'numerazione non consecutiva: {c} {lv}')
        if len(x) != dich[(c, lv)]:
            avvisi.append(f'{c} {lv}° livello: intestazione {dich[(c, lv)]}, voci {len(x)}')
        out[c][str(lv)] = [x[k] for k in sorted(x)]
        tot += len(x)

# Arcanista e Oracolo: nel Vol. 2 la lista è identica a quella dello Stregone / del Sacerdote → restano alias
ALIAS = {'Arcanista': 'Stregone', 'Oracolo': 'Sacerdote'}
for a, b in ALIAS.items():
    if a in out:
        if out[a] != out[b]:
            sys.exit(f'lista di {a} diversa da quella di {b}: va decisa a parte')
        del out[a]

LI = {1: 1, 2: 4, 3: 6, 4: 8, 5: 10, 6: 12, 7: 14, 8: 16, 9: 18}
pergamene = {str(l): {'li': LI[l], 'prezzo': 25 * l * LI[l], 'cd': 10 + l + l // 2 + 1} for l in LI}
assert [pergamene[str(l)]['prezzo'] for l in LI] == [25, 200, 450, 800, 1250, 1800, 2450, 3200, 4050]

dati = {
    'fonte': 'Vol. 2 - Classi 2.5.9 (Lista degli Incantesimi da …)',
    'classi': out,
    'alias': ALIAS,
    'pergamene': pergamene,
    'avvisi': avvisi,
}
json.dump(dati, open(os.path.join(R, 'incantesimi.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(f'{len(out)} liste, {tot} incantesimi')
for a in avvisi:
    print('avviso:', a)
