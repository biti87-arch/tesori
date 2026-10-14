"""Controllo del database v1.2 contro il Manuale dei Tesori v2.7.1 e confronto con la v1.1.
Uso: python3 sorgenti/verifica_v12.py  → stampa conteggi ed errori; scrive confronto_v11_v12.md"""
import json, os, re, sys, zipfile
from lxml import etree
R = os.path.dirname(os.path.abspath(__file__)); W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
v11 = json.load(open(os.path.join(R, 'tesori_db_v1.1.json'))); v12 = json.load(open(os.path.join(R, 'tesori_db_v1.2.json')))
B = list(etree.fromstring(zipfile.ZipFile(os.path.join(R, 'docx', 'Manuale_dei_Tesori_v2.7.1.docx')).read('word/document.xml')).find(W + 'body'))
tx = lambda e: ''.join(t.text or '' for t in e.iter(W + 't'))
err = []; man = {}
for i, e in enumerate(B[:-1]):
    m = e.tag == W + 'p' and re.match(r'^Grado (1/2|\d+) \(.*\) \(tira 1–(\d+)\)$', tx(e).strip())
    if m and B[i + 1].tag == W + 'tbl':
        g = '½' if m.group(1) == '1/2' else m.group(1)
        for tr in B[i + 1].findall(W + 'tr')[1:]:
            c = [tx(tc) for tc in tr.findall(W + 'tc')]; man[(g, int(c[0]))] = c[1].replace('*', '').strip()
ix = {(o['grado'], o['n']): o for o in v12['oggetti']}
if set(ix) != set(man): err.append('righe diverse dal manuale')
for k, t in man.items():
    if ix[k]['nome_tabella'] != t: err.append(f'G{k[0]} #{k[1]}: {ix[k]["nome_tabella"]!r} ≠ {t!r}')
    m = re.search(r'tira 1-(\d+) sulla tabella Pietre Ioun', t)
    if m:
        rr = ix[k]['rimando_rif']; n = sum(1 for p in v12['sottotabelle']['pietre_ioun'] if p['grado'] == rr['grado'])
        if n != int(m.group(1)): err.append(f'G{k[0]} #{k[1]}: pietre ioun {n} ≠ {m.group(1)}')
    m = re.search(r'tira 1-(\d+) sulla tabella (Granate|Armi alchemiche|Oggetti di utilità|Sieri e rimedi)', t)
    if m and len(ix[k]['rimando_rif']['n']) != int(m.group(1)): err.append(f'G{k[0]} #{k[1]}: voci alchemiche')
# confronto v1.1 → v1.2 (per id_riga, nome della riga del manuale)
old = {(o['grado'], o['nome_tabella']): o for o in v11['oggetti']}
CAMPI = ['nome_italiano', 'prezzo', 'effetto', 'nota', 'rimando_rif', 'categoria']
log = []
for o in v12['oggetti']:
    a = next((x for x in v11['oggetti'] if x['id_riga'] == o['id_riga']), None)
    if a is None or a['nome_tabella'] != o['nome_tabella'] and a.get('categoria') != o['categoria']:
        log.append(f"- {o['id_riga']}: **nuova o spostata** — {o['nome_italiano']}"); continue
    ch = [c for c in CAMPI if a.get(c) != o.get(c)]
    if ch: log.append(f"- {o['id_riga']} {o['nome_italiano']}: " + ', '.join(ch))
open(os.path.join(R, '..', 'confronto_v11_v12.md'), 'w').write('# Database v1.1 → v1.2: righe dei gradi cambiate\n\n(il nome in tabella è riallineato al manuale v2.7.1 per tutte le righe; qui solo i campi usati dall\'app)\n\n' + '\n'.join(log) + '\n')
print(len(man), 'righe del manuale controllate;', len(log), 'righe cambiate rispetto alla v1.1')
for e in err: print('ERRORE:', e)
sys.exit(1 if err else 0)
