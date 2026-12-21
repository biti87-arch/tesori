"""Database v1.1 → v1.2: allineamento al Manuale dei Tesori v2.7.1 e al Vol. 3 (dal 30/11/2026 il 2.6, prima il 2.5.5: dati alchemici identici)
(Tesori_v2.7.1_correzioni_design_v1.md, sezione «Da allineare nell'app»).
Uso: python3 sorgenti/aggiorna_db_v12.py
Legge: tesori_db_v1.1.json, docx/Manuale_dei_Tesori_v2.7.1.docx, docx/Vol. 3 - Miscellanea 2.6.docx
Scrive: tesori_db_v1.2.json (stampa solo conteggi ed errori).
- Righe dei gradi: nome in tabella = testo del manuale v2.7.1 (2.667 righe); G½ #94 e G1 #127 pietre ioun (pergamene del G1 → 128–133);
  G4 #24/#32 pozioni di 3° (D3); pergamene sempre a classe casuale (B2); note D7, G4 #64 (A3); K5; G½ #22 testo del Vol. 3.
- Sotto-tabelle: alchemiche nell'ordine e con le voci brevi del manuale (Granate 1–18), testi e CD / ore del Vol. 3
  (via «(stimata)»); pietre ioun Oro nodulo e Tormalina sfera (D9, D10); nota delle pergamene.
- Regole: testi del Cap. 1, 2 e 4 cambiati nella v2.7.1 (K6, K9, K10/D8, D11, A8, sezione Pergamene).
- Segnalazioni K: tutte applicate nella v2.7.1 → stato nell'elenco, tolte dalle righe.
- Dal 30/11/2026 (database v1.2.1, Tesori_app_design_v2.md §I): armi nuove del Vol. 3 2.6 (Kukri, Falcione) e CORREZIONI in fondo
  (nomi dei talenti secondo il Vol. 5 3.0: errori del Manuale dei Tesori v2.7.1, da togliere quando il manuale li corregge)."""
import json, os, re, sys, zipfile
from lxml import etree

R = os.path.dirname(os.path.abspath(__file__))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
P = lambda *a: os.path.join(R, *a)
db = json.load(open(P('tesori_db_v1.1.json'), encoding='utf8'))
O, S, RG = db['oggetti'], db['sottotabelle'], db['regole']
N = lambda s: re.sub(r'\s+', ' ', (s or '').replace('’', "'")).strip()
err = []

def corpo(f):
    return etree.fromstring(zipfile.ZipFile(f).read('word/document.xml')).find(W + 'body')
tx = lambda e: ''.join(t.text or '' for t in e.iter(W + 't'))
righe = lambda tbl: [[tx(tc) for tc in tr.findall(W + 'tc')] for tr in tbl.findall(W + 'tr')]

# ---------- manuale v2.7.1 ----------
B = list(corpo(P('docx', 'Manuale_dei_Tesori_v2.7.1.docx')))
PAR = [tx(e).strip() for e in B if e.tag == W + 'p']
GR, SOTTO, NOTE = {}, {}, {}
for i, e in enumerate(B[:-1]):
    if e.tag != W + 'p':
        continue
    t = tx(e).strip()
    j = i + 1
    if B[j].tag != W + 'tbl':
        continue
    m = re.match(r'^Grado (1/2|\d+) \(.*\) \(tira 1–(\d+)\)$', t)
    if m:
        g = '½' if m.group(1) == '1/2' else m.group(1)
        rr = righe(B[j])[1:]
        GR[g] = [(int(r[0]), r[1]) for r in rr]
        assert [n for n, _ in GR[g]] == list(range(1, int(m.group(2)) + 1)), g
        k = j + 1
        while k < len(B) and B[k].tag == W + 'p':
            s = tx(B[k]).strip()
            if s.startswith(('Grado ', 'Capitolo')):
                break
            mm = re.match(r'^(\d+) · (.*?): (.*)$', s, re.S)
            if mm:
                NOTE[(g, int(mm.group(1)))] = mm.group(3).strip()
            k += 1
    else:
        SOTTO.setdefault(t, righe(B[j]))
assert sum(len(v) for v in GR.values()) == 2667

# ---------- Vol. 3 (2.6) ----------
V3 = {}
V3DOCX = P('docx', 'Vol. 3 - Miscellanea 2.6.docx')
for t in corpo(V3DOCX).iter(W + 'tbl'):
    rr = righe(t)
    if not rr or 'Descrizione' not in rr[0]:
        continue
    h = rr[0]
    for r in rr[1:]:
        if len(r) == len(h):
            V3.setdefault(N(r[0]), dict(zip(h, r)))

# ========== RIGHE DEI GRADI ==========
idx = {(o['grado'], o['n']): o for o in O}
gv = lambda g: 0.5 if g == '½' else int(g)
ID = lambda g, n: f"G{'0.5' if g == '½' else g}-{n}"
NMAX = lambda g: min(9, int(gv(g) // 2) + 1)
def nuova(g, n, **kw):
    o = {'id_riga': ID(g, n), 'grado': g, 'n': n, 'nome_tabella': '', 'nome_italiano': '', 'nome_originale': '', 'id_oggetto': '',
         'fonte': 'Rimando', 'tipo_riga': 'rimando', 'rimando': '', 'rimando_rif': None, 'categoria': 'Meraviglioso', 'slot': '',
         'prezzo': None, 'prezzo_stimato': False, 'prezzo_variabile': '', 'fuori_fascia': False, 'effetto': '', 'nota': '',
         'stato_nota': '', 'set': '', 'origine': 'aggiunta v2.7.1', 'livello_minimo': max(1, int(gv(g))), 'segnalazioni': ''}
    o.update(kw); return o

# G1: pergamene 127–132 → 128–133, poi G1 #127 pietra ioun (D4)
for n in range(132, 126, -1):
    o = idx.pop(('1', n)); assert o['categoria'] == 'Pergamena', n
    o['n'] = n + 1; o['id_riga'] = ID('1', n + 1); idx[('1', n + 1)] = o
idx[('1', 127)] = nuova('1', 127, nome_italiano='Pietra ioun di grado 1', rimando='Pietre ioun grado 1, 1–15',
                        rimando_rif={'foglio': 'pietre_ioun', 'grado': '1'})
p05 = [p for p in S['pietre_ioun'] if p['grado'] == '½']; assert len(p05) == 1
idx[('½', 94)] = nuova('½', 94, nome_italiano='Pietra ioun di grado ½ (grigio spento)', rimando='Pietre ioun grado ½ #1 (Grigio spento)',
                       rimando_rif={'foglio': 'pietre_ioun', 'grado': '½', 'n': 1}, prezzo=p05[0]['prezzo'], effetto=p05[0]['effetto'])

# nome in tabella = testo del manuale v2.7.1
for g, rr in GR.items():
    for n, t in rr:
        o = idx.get((g, n))
        if o is None:
            err.append(f'riga mancante G{g} #{n}'); continue
        o['nome_tabella'] = t.replace('*', '').strip()
assert len(idx) == 2667, len(idx)

# D3: pozioni di 3° livello (A15: 50 × livello × LI)
for n, inc in ((24, 'Cura ferite gravi'), (32, 'Rimuovi malattia')):
    o = idx[('4', n)]
    o.update(nome_italiano=f'Pozione di {inc}', prezzo=50 * 3 * 9,
             effetto=f'Pozione di {inc} (incantesimo di 3° livello, LI 9). Prezzo = 50 × livello × LI (A15).')

# B2 (14/10): pergamene sempre a classe casuale
k = 0
for o in idx.values():
    if o['categoria'] == 'Pergamena':
        g = o['grado']
        o.update(nome_italiano=f'Pergamene di grado {g}', rimando=f'Pergamene: livello massimo {NMAX(g)}°, classe casuale',
                 rimando_rif={'foglio': 'pergamene', 'grado': g, 'classe': None}); k += 1
assert k == 121, k

# Note: D7, A3 (G4 #64), note tolte
for g, n in (('5', 3), ('5', 10), ('11', 75), ('19', 12), ('4', 64)):
    idx[(g, n)].update(nota=NOTE[(g, n)], stato_nota='applicata')
for g, n in (('8', 21), ('12', 26), ('12', 46), ('17', 15)):
    assert (g, n) not in NOTE
    idx[(g, n)].update(nota='', stato_nota='')

# K5: tag in maiuscolo
o = idx[('16', 42)]; o['effetto'] = o['effetto'].replace('[influenza mentale]', '[INFLUENZA MENTALE]')
o = idx[('12', 18)]; o['effetto'] = o['effetto'].replace('[PAURA E INFLUENZA MENTALE]', '[PAURA e di INFLUENZA MENTALE]')
# G½ #22: testo del Vol. 3 (D13)
o = idx[('½', 22)]; o['effetto'] = N(V3['Siero anti malattia']['Descrizione']); o['fonte'] = 'Vol. 3'

# Segnalazioni: tutte applicate nella v2.7.1
for o in idx.values():
    o['segnalazioni'] = ''
for s in db['segnalazioni']:
    s['stato'] = 'applicata (Manuale dei Tesori v2.7.1, Vol. 2 2.5.9, Vol. 3 2.5.5)'

ORD = {g: i for i, g in enumerate(['½'] + [str(i) for i in range(1, 21)])}
db['oggetti'] = O = sorted(idx.values(), key=lambda o: (ORD[o['grado']], o['n']))

# ========== SOTTO-TABELLE ==========
# alchemiche: ordine, grado, rarità, prezzo e voce breve del manuale; testo e CD / ore del Vol. 3
A = S['alchemiche']
TAB = {'Sieri e rimedi': 'Sieri e rimedi — i sieri si inoculano con una siringa', 'Oggetti di utilità': 'Oggetti di utilità',
       'Armi alchemiche': 'Armi alchemiche', 'Granate': 'Granate — degli ingegneri bellici (Vol. 3)'}
def costo(s):
    v, u = s.split(); v = float(v.replace('.', '').replace(',', '.'))
    return round(v / 10, 2) if u == 'ma' else v
vecchio_n = {}
for tab, tit in TAB.items():
    voci = {N(x['oggetto']): x for x in A if x['tabella'] == tab}
    rr = SOTTO[tit][1:]
    assert len(rr) == len(voci), tab
    for r in rr:
        n, nome, c, grado, breve = int(r[0]), N(r[1]), r[2], r[3], r[4]
        x = voci[nome]
        vecchio_n[(tab, x['n'])] = n
        m = re.match(r'^(1/2|\d+)(?: \((Raro|Rarissimo)\))?$', grado)
        x.update(n=n, grado='½' if m.group(1) == '1/2' else m.group(1), rarita=m.group(2) or '', effetto_breve=breve)
        p = costo(c)
        if x['prezzo'] != p:
            err.append(f'prezzo diverso {tab} {nome}: db {x["prezzo"]}, manuale {p}')
cambiati = 0
for x in A:
    v = V3.get(N(x['oggetto']))
    if not v:
        continue
    cd = v.get('CD / h') or v.get('CD / ore')
    if cd and x['cd_ore'] != cd:
        x['cd_ore'] = cd; cambiati += 1
    d3 = N(v['Descrizione'])
    if N(x['effetto']) != d3:
        x['effetto'] = d3; cambiati += 1
    if 'aggiunta v2.7.1' in x['fonte']:
        x['fonte_effetto'] = 'Vol. 3 2.6'
A.sort(key=lambda x: (x['tabella'], x['n']))
for x in A:
    assert '(stimata)' not in (x['cd_ore'] or ''), x['oggetto']
# rimandi alle sotto-tabelle alchemiche: numeri nuovi
for o in O:
    rr = o.get('rimando_rif')
    if rr and rr.get('foglio') == 'alchemiche' and rr['tabella'] in TAB:
        nn = sorted(vecchio_n[(rr['tabella'], n)] for n in rr['n'])
        sel = sorted(x['n'] for x in A if x['tabella'] == rr['tabella'] and x['grado'] == rr['grado'])
        if nn != sel:
            err.append(f'{o["id_riga"]}: voci {nn} ≠ voci del grado {sel}')
        rr['n'] = nn
        o['rimando'] = f'{rr["tabella"]}, grado {rr["grado"]}, voci ' + (f'{nn[0]}–{nn[-1]}' if len(nn) > 1 else str(nn[0]))
assert idx[('½', 86)]['rimando_rif']['n'] == list(range(1, 15)) and idx[('1', 123)]['rimando_rif']['n'] == [15, 16, 17, 18]

# pietre ioun: D9, D10 (testo del manuale)
ION = {}
for t, rr in SOTTO.items():
    m = re.match(r'^Grado (1/2|\d+) \(tira 1–\d+\)$', t)
    if m and rr[0][:2] == ['N', 'Pietra']:
        ION['½' if m.group(1) == '1/2' else m.group(1)] = {int(r[0]): r for r in rr[1:]}
k = 0
for p in S['pietre_ioun']:
    r = ION.get(p['grado'], {}).get(p['n'])
    if r and N(r[-1]) != N(p['effetto']):
        p['effetto'] = r[-1]; k += 1
assert k == 3, k
S['pergamene']['nota'] = ('N = metà del grado per difetto + 1 (massimo 9°); livelli sotto il 1° → 1°; al grado ½ al massimo 2 pergamene. '
                          'Classe sempre casuale fra le liste del Vol. 4 (Cap. 2) che hanno il livello N (Arcanista → Stregone, Oracolo → Sacerdote).')

# ========== REGOLE ==========
def testo_man(inizio):
    l = [p for p in PAR if p.startswith(inizio)]
    assert len(l) == 1, inizio
    return l[0]
TR = RG['testi_regole']
def sostituisci(inizio_vecchio, inizio_nuovo):
    i = [k for k, x in enumerate(TR) if x['testo'].startswith(inizio_vecchio)]
    assert len(i) == 1, inizio_vecchio
    TR[i[0]]['testo'] = testo_man(inizio_nuovo)
sostituisci('Ad esempio, se i personaggi sono di 8°', 'Ad esempio, se i personaggi sono di 8°')
sostituisci('Rarità:', 'Rarità:')
sostituisci('La meccanica di composizione resta invariata', 'Dal grado 3, ogni tesoro è per metà')
sostituisci('Le tinture alchemiche sono sostanze', 'Le tinture alchemiche sono sostanze')
for v in ('– Niente armatura:', '– Niente scudo:', '– Niente armi:'):
    sostituisci(v, v)
sostituisci('– Le parti per una seconda arma', '– Le parti per una seconda arma')
# sezione Pergamene (Cap. 2), dopo i Veleni
iv = max(k for k, x in enumerate(TR) if x['capitolo'] == 'Veleni')
i0 = PAR.index('Pergamene', PAR.index('Veleni'))
nuovi = [{'capitolo': 'Pergamene', 'sezione': '', 'testo': p} for p in PAR[i0 + 1:PAR.index('Sotto-Tabelle Alchemiche di Rimando')] if p]
TR[iv + 1:iv + 1] = nuovi
for x in TR:
    if x['testo'] not in PAR:
        err.append('testo delle regole assente dal manuale: ' + x['testo'][:60])
RG['equipaggiamento_partenza'] = [x['testo'] for x in TR if x['capitolo'].startswith('Capitolo 4')]
RG['composizione'] = {'righe': RG.pop('composizione_app')['righe'],
                      'testo': [x['testo'] for x in TR if x['sezione'] == 'Composizione del tesoro']}


# ========== ARMI NUOVE DEL VOL. 3 2.6 (30/11/2026) ==========
# Le armi vengono dal database della fase 4: si aggiungono quelle delle tabelle «Armi semplici» e «Armi da guerra» del Vol. 3
# che mancano (le armi da fuoco restano fuori, come nella fase 4); per quelle presenti si controlla il prezzo.
AR = S['armi_armature_vol3']
nomi_ar = {a['nome']: a for a in AR}
aggiunte, ultimo = [], ''
for el in corpo(V3DOCX):
    if el.tag == W + 'p' and tx(el).strip():
        ultimo = tx(el).strip()
    if el.tag != W + 'tbl' or ultimo not in ('Armi semplici', 'Armi da guerra'):
        continue
    rr = [[tx(tc).strip() for tc in tr.findall(W + 'tc')] for tr in el.findall(W + 'tr')]
    if rr[0][:3] != ['Arma', 'Costo', 'DanniTgl P']:
        continue
    gruppo = 'Arma semplice' if ultimo == 'Armi semplici' else 'Arma da guerra'
    sotto = ''
    for r in rr[1:]:
        if len(r) == 1:
            sotto = r[0]; continue
        nome, costo_, dp, dm, gitt, crit, tipo, spec = r[:8]
        prezzo = costo(costo_) if costo_ not in ('—', '-') else None
        if nome in nomi_ar:
            if nomi_ar[nome]['prezzo'] != prezzo:
                err.append(f'prezzo diverso {nome}: db {nomi_ar[nome]["prezzo"]}, Vol. 3 {prezzo}')
            continue
        det = f'danni {dp}/{dm}, critico {crit}, tipo {tipo}' + (f', gittata {gitt}' if gitt not in ('—', '-') else '') + (f', {spec}' if spec not in ('—', '-') else '')
        a = {'tipo': 'Arma', 'categoria': f'{gruppo} – {sotto}', 'nome': nome, 'prezzo': prezzo, 'dettagli': det}
        stessa = [k for k, x in enumerate(AR) if x['categoria'] == a['categoria']]
        assert stessa, a
        dopo = [k for k in stessa if AR[k]['nome'] > nome]
        AR.insert(dopo[0] if dopo else stessa[-1] + 1, a); aggiunte.append(nome)
assert sorted(aggiunte) == ['Falcione', 'Kukri'], aggiunte

# ========== CORREZIONI (Vol. 5 3.0, Massy 30/11/2026): dal 21/12/2026 sono nel Manuale dei Tesori v2.7.2 (passo v1.3) ==========
# Errori del Manuale dei Tesori v2.7.1 sui talenti: da togliere quando il manuale li corregge.
CORREZIONI = [   # (testo nel manuale, testo corretto, numero di sostituzioni atteso)
    ('Incantesimi apocalittici', 'Incantesimi disastrosi', 1),
    ('Incantesimi senza mente', 'Incantesimi induttivi', 1),
    ('Incantesimi umbrali', 'Incantesimi ombratili', 1),
    ('Rapidità (come il talento)', 'Agile (come il talento)', 1),          # Turchese sfera: Fleet
    ('Robustezza (talento)', 'Resistenza fisica (talento)', 2),           # Scarlatto e verde cabochon: Endurance
    ('prova influenzata da Robustezza.', 'prova influenzata da Resistenza fisica.', 2),   # pietre incrinate (Endurance)
    ('Vigilanza (talento)', 'Allerta (talento)', 2),                      # Blu scuro romboide (pietra e riga del G12): Alertness
    (' o il talento Fortuna adattabile', '', 1),                          # tratto razziale, non talento
]
def sostituisci_testi(o, a, b):
    if isinstance(o, dict):
        n = 0
        for k in o:
            if isinstance(o[k], str) and a in o[k]:
                n += o[k].count(a); o[k] = o[k].replace(a, b)
            else:
                n += sostituisci_testi(o[k], a, b)
        return n
    if isinstance(o, list):
        return sum(sostituisci_testi(x, a, b) for x in o)
    return 0
for a, b, n in CORREZIONI:
    k = sostituisci_testi({'o': O, 's': S}, a, b)
    if k != n:
        err.append(f'correzione «{a}»: {k} sostituzioni, attese {n}')
# verghe: Incantesimi della cripta (Crypt Spell) non è nel Vol. 5 → tolta; Incantesimi consacrati (+2 nel Vol. 5) → gruppo +2
VM = S['verghe_metamagiche']
assert sum(v['talento'] == 'Incantesimi della cripta' for v in VM) == 1
VM[:] = [v for v in VM if v['talento'] != 'Incantesimi della cripta']
prezzi2 = next(v for v in VM if v['verga'] == '+2')
for v in VM:
    if v['talento'] == 'Incantesimi consacrati':
        v.update(verga='+2', prezzo_minore=prezzi2['prezzo_minore'], prezzo_normale=prezzi2['prezzo_normale'],
                 prezzo_superiore=prezzi2['prezzo_superiore'], tiro_manuale=None)
VM.sort(key=lambda v: (v['verga'], v['talento']))
for g in ('+1', '+2', '+3'):
    for i, v in enumerate([v for v in VM if v['verga'] == g], 1):
        v['tiro'] = i
assert [sum(v['verga'] == g for v in VM) for g in ('+1', '+2', '+3')] == [22, 18, 3]

db['versione'] = 'Tesori database v1.2.1 (Manuale dei Tesori v2.7.1, Vol. 3 2.6, Vol. 4 2.4.5, Vol. 5 3.0)'
json.dump(db, open(P('tesori_db_v1.2.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(O), 'righe;', len(A), 'voci alchemiche,', cambiati, 'campi dal Vol. 3;', len(nuovi), 'paragrafi Pergamene;', len(aggiunte), 'armi nuove;', len(VM), 'verghe')
for e in err:
    print('ERRORE:', e)
sys.exit(1 if err else 0)
