"""Database v1.2 → v1.3: allineamento al Manuale dei Tesori v2.7.2 (21/12/2026) e v2.7.3 (22/12/2026, database v1.3.1).

Legge: tesori_db_v1.2.json, docx/Manuale_dei_Tesori_v2.7.3.docx, patch_272/ (gli stessi script p1–p8 che hanno fatto
il manuale 2.7.2 dal 2.7.1: le sostituzioni di testo si rifanno qui su tutti i testi del database).
Scrive: tesori_db_v1.3.json (quello usato dall'app).
- Righe dei gradi: nome in tabella = testo del manuale v2.7.2 (2.670 righe: G10 #189, G13 #186–187 nuove); righe diventate
  «Oggetto difensivo», «Oggetto di potenziamento» o «Cristallo di potenziamento di grado 2» copiano una riga dello stesso tipo;
  nome italiano = nome della tabella (i 284 nomi inglesi tradotti, gli strumenti dei bardi, Boccale del brindisi…).
- Testi: sostituzioni di p1–p6 e p8, tag (T1–T5), prezzi e CD cambiati (I3–I7, I16), nomi originali con nomi propri tolti (G3–G5).
- Le CORREZIONI di aggiorna_db_v12.py (talenti del Vol. 5) sono ora nel manuale 2.7.2: qui si controlla solo che il database
  le abbia già.
- v2.7.3: Tabarda del disincarnato (G10 #22) incorporea e visibile, senza Piano Etereo; il testo si legge dal manuale."""
import copy, importlib, json, os, re, sys, types, zipfile
from lxml import etree

R = os.path.dirname(os.path.abspath(__file__))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
P = lambda *a: os.path.join(R, *a)
db = json.load(open(P('tesori_db_v1.2.json'), encoding='utf8'))
O, S = db['oggetti'], db['sottotabelle']
err, avvisi = [], []
tx = lambda e: ''.join(t.text or '' for t in e.iter(W + 't'))
righe = lambda tbl: [[tx(tc) for tc in tr.findall(W + 'tc')] for tr in tbl.findall(W + 'tr')]

# ---------- manuale v2.7.2: tabelle dei gradi ----------
B = list(etree.fromstring(zipfile.ZipFile(P('docx', 'Manuale_dei_Tesori_v2.7.3.docx')).read('word/document.xml')).find(W + 'body'))
GR = {}
for i, e in enumerate(B[:-1]):
    if e.tag == W + 'p' and B[i + 1].tag == W + 'tbl':
        m = re.match(r'^Grado (1/2|\d+) \(.*\) \(tira 1–(\d+)\)$', tx(e).strip())
        if m:
            g = '½' if m.group(1) == '1/2' else m.group(1)
            GR[g] = [(int(r[0]), r[1]) for r in righe(B[i + 1])[1:]]
            assert [n for n, _ in GR[g]] == list(range(1, int(m.group(2)) + 1)), g
assert sum(len(v) for v in GR.values()) == 2670

idx = {(o['grado'], o['n']): o for o in O}
ID = lambda g, n: f"G{'0.5' if g == '½' else g}-{n}"
RIMANDI = ('Oggetto difensivo', 'Oggetto di potenziamento')
def modello(g, nome):
    l = [o for o in O if o['grado'] == g and o['nome_tabella'] == nome]
    assert l, (g, nome)
    return l[0]
cambiate = nuove = 0
for g, rr in GR.items():
    for n, t in rr:
        nome = t.replace('*', '').strip()
        o = idx.get((g, n))
        if o is not None and o['nome_tabella'] == nome:
            continue
        if nome in RIMANDI or nome.startswith('Cristallo di potenziamento di grado'):
            x = copy.deepcopy(modello(g, nome)); x.update(id_riga=ID(g, n), n=n, origine='v2.7.2')
            nuove += o is None; cambiate += o is not None
            idx[(g, n)] = x
        elif o is None:
            err.append(f'riga nuova inattesa G{g} #{n}: {nome}')
        else:
            o.update(nome_tabella=nome, nome_italiano=nome); cambiate += 1
assert nuove == 3, nuove
ORD = {g: i for i, g in enumerate(['½'] + [str(i) for i in range(1, 21)])}
db['oggetti'] = O = sorted(idx.values(), key=lambda o: (ORD[o['grado']], o['n']))
assert len(O) == 2670

# ---------- sostituzioni di testo (le stesse del manuale) ----------
def stringhe(o, f):
    """applica f a tutte le stringhe di o (dict/list), restituisce il numero di stringhe cambiate"""
    n = 0
    for k in (range(len(o)) if isinstance(o, list) else list(o)):
        v = o[k]
        if isinstance(v, str):
            w = f(v)
            if w != v: o[k] = w; n += 1
        elif isinstance(v, (dict, list)):
            n += stringhe(v, f)
    return n
DATI = {'o': O, 's': S, 'r': db['regole']}

class Finto:
    """al posto del motore del docx: rep() sostituisce nei testi del database; le modifiche di tabella si fanno sotto"""
    def __init__(self): self.log = []
    def rep(self, old, new, n=1, scope=None, ctx=None, colora=True):
        k = [0]
        def f(s):
            if old in s and (ctx is None or ctx in s):
                k[0] += s.count(old); return s.replace(old, new)
            return s
        stringhe(DATI, f)
        self.log.append((old, new, k[0]))
        if k[0] == 0:
            avvisi.append(f'non nel database: «{old[:70]}»')
    def set_cell(self, *a, **k): pass
    def tab(self, n): return None
    def paras(self, scope=None): return []
    def rows(self, n): return []
finto = types.ModuleType('eng'); finto.q = lambda t: t
finto.set_rows = finto.add_row = finto._set_cell_text = lambda *a, **k: None
sys.modules['eng'] = finto
sys.path.insert(0, P('patch_272'))
e = Finto()
for m in ('p1_regole', 'p2_talenti', 'p3_nomi_incantesimi', 'p4_incantesimi_inesistenti', 'p5_golarion', 'p6_incongruenze', 'p8_refusi'):
    mod = importlib.import_module(m)
    if m == 'p6_incongruenze':
        mod.intestazione_gioielli = lambda *a: None
    mod.run(e)

# solo nel database: Bandura (Missiva), Stendardo (crociate), note «Rinominato perché …» con nomi di D&D
for a, b, n in (('Lampo, Luce, Messaggio* e Scintilla', 'Lampo, Luce, Missiva e Scintilla', 1),
                ('Lampo, Luce, Messaggio e Scintilla', 'Lampo, Luce, Missiva e Scintilla', 2)):
    e.rep(a, b, n)
for o in O:
    if o['nome_tabella'] == 'Stendardo del signore (crociate)' and o['nota'] == 'Santificare.':
        o['nota'] = 'Consente di lanciare Santificare una volta al giorno.'
print('note «Rinominato perché» tolte:', stringhe(DATI, lambda s: re.sub(r' Rinominat[oi] perché [^.]*\.', '', s)))

# ---------- tag (T1–T5) ----------
RX_TAG = r'\[[^\]]*\]'
RX_EFFETTI = re.compile(r'(effett[oi] di\s+)(' + RX_TAG + r'(?:(?:\s*,\s*|\s+[eo]\s+(?:di\s+)?)' + RX_TAG + r')*)', re.I)
RX_COPPIA = re.compile(r'\[([^\]\[]+)\] (e|o) di \[([^\]\[]+)\]')
def tag(s):
    s = RX_COPPIA.sub(lambda m: f'[{m.group(1)} {m.group(2)} di {m.group(3)}]', s)
    s = s.replace('[INFLUENZA MENTALE] e [compulsione]', '[INFLUENZA MENTALE e di COMPULSIONE]')
    s = s.replace('[METAMORFOSI] o [pietrificazione]', '[METAMORFOSI o di PIETRIFICAZIONE]')
    s = s.replace('un effetto di charme, compulsione o possessione', 'un effetto di [CHARME o di COMPULSIONE o di POSSESSIONE]')
    s = s.replace('quando subisce un Effetto di [PAURA]', 'quando subisce un effetto di [PAURA]')
    cov = [(m.start(2), m.end(2)) for m in RX_EFFETTI.finditer(s)]
    out, k = '', 0
    for m in re.finditer(r'\[[^\]a-z]*[A-Z][^\]a-z]*\]', s):
        if any(a <= m.start() < b for a, b in cov) or (m.start() and s[m.start() - 1] == '/'):
            continue
        out += s[k:m.start()] + m.group(0).lower(); k = m.end()
    return out + s[k:]
print('testi con tag cambiati:', stringhe({'o': O, 's': S}, tag))

# ---------- prezzi, CD, gioielli (I3–I7, I16) ----------
def oggetto(nome, campo='nome_italiano'):
    l = [o for o in O if o[campo] == nome and o['tipo_riga'] == 'oggetto']
    assert l, nome
    return l
for nome, p in (('Fionda stordente', 5810), ("Freccia dell'oscurità", 55), ('Freccia di rampicanti', 55), ('Guanti della tempesta', 6610)):
    for o in oggetto(nome):
        o['prezzo'] = p
for x in S['gioielli']:
    if x['tipo'] == 'minore' and x['pietra'] in ('Agata', 'Cianite', 'Fluorite', 'Giada', 'Nefrite', 'Dimatite', 'Quarzo'):
        x['prezzo'] = 45
    if x['pietra'] == 'Rubino':
        x['cd_ore'] = x['cd_ore'].replace('26', '22')
assert sum(x['prezzo'] == 45 for x in S['gioielli'] if x['tipo'] == 'minore') == 12
for x in S['gioielli']:
    if x['pietra'] == 'Malachite':
        pass   # R15: invariata (Pilotare mezzi terrestri esiste)

# I14: tabella di partenza del marzialista, tiro 14
k = [x for x in S['armi_di_classe'] if x['esito'] == 'Spada dentata']
assert len(k) == 1 and k[0]['tiro'] == '14'; k[0]['esito'] = 'Sciabola dentata'

# ---------- nomi originali con nomi propri (G3–G5) ----------
PROPRI = ('Ehlonna', 'Gwaeron', 'Gruumsh', 'Boccob', 'Daern', 'Beholder', 'Fochlucan', 'Mac-fuirmidh', 'Doss', 'Canaith', 'Anstruth',
          'Ollamh', 'Cayden', 'Aspide', 'Assassino Rosso', "Cavaliere dell'Aquila", 'Rostland', 'Leng', 'Fanciulla', 'Signifer', 'Wayang')
k = 0
for o in O:
    if any(p in (o['nome_originale'] or '') for p in PROPRI):
        o['nome_originale'] = ''; k += 1
for x in S.get('bonus_set', []):
    for pz in x['pezzi']:
        if any(p in (pz.get('originale') or '') for p in PROPRI):
            pz['originale'] = ''; k += 1
print('nomi originali tolti:', k)

# ---------- v2.7.3: Tabarda del disincarnato (descrizione completa nelle note del grado 10) ----------
INIZIO = '22 · Tabarda del disincarnato (Tabard of the disembodied): Torso, 6.000 mo. '
voci = [tx(p).strip() for p in B if p.tag == W + 'p' and tx(p).strip().startswith(INIZIO)]
assert len(voci) == 1, 'Tabarda del disincarnato non trovata nel manuale'
tabarda = idx[('10', 22)]
assert (tabarda['nome_tabella'], tabarda['slot'], tabarda['prezzo']) == ('Tabarda del disincarnato', 'Torso', 6000)
tabarda.update(effetto=voci[0][len(INIZIO):], nota='', stato_nota='')

# ---------- controlli ----------
VM = S['verghe_metamagiche']
for g, mod in (('+1', 'V1'), ('+2', 'V2')):
    atteso = ['Incantesimi ' + v for v in getattr(importlib.import_module('p2_talenti'), mod)]
    if [v['talento'] for v in VM if v['verga'] == g] != atteso:
        err.append(f'verghe {g} diverse dal manuale')
TESTO = json.dumps({'o': O, 's': S}, ensure_ascii=False)
for vecchio in ('Robustezza (talento)', 'Vigilanza (talento)', 'Fortuna adattabile', 'Incantesimi della cripta', 'Volo giornaliero',
                'Occhi indagatori', 'Caduta morbida', 'Forma ferina', 'Sopportare gli elementi', 'CMD contro', 'Boccale di Cayden'):
    if vecchio in TESTO and not (vecchio == 'Caduta morbida' and TESTO.count(vecchio) == 2):
        err.append(f'ancora nel database: {vecchio} ({TESTO.count(vecchio)})')
nomi = {(o['grado'], o['n']): o['nome_tabella'] for o in O}
for g, rr in GR.items():
    for n, t in rr:
        if nomi[(g, n)] != t.replace('*', '').strip():
            err.append(f'G{g} #{n}: nome diverso dal manuale')

db['versione'] = 'Tesori database v1.3.1 (Manuale dei Tesori v2.7.3, Vol. 3 2.6, Vol. 4 2.4.5, Vol. 5 3.0)'
json.dump(db, open(P('tesori_db_v1.3.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
fatte = sum(1 for *_, k in e.log if k)
print(len(O), 'righe;', cambiate, 'righe cambiate,', nuove, 'nuove;', fatte, 'sostituzioni di testo trovate su', len(e.log))
for a in avvisi:
    print('AVVISO:', a)
for x in err:
    print('ERRORE:', x)
sys.exit(1 if err else 0)
