# Sezione 9: nomi inglesi nelle tabelle dei gradi -> nomi italiani (64 automatici + nomi_tradotti.tsv)
import os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dati')
def run(e):
    righe = []
    for f in ('nomi_automatici.tsv', 'nomi_tradotti.tsv'):
        righe += [l.rstrip('\n').split('\t') for l in open(os.path.join(D, f), encoding='utf-8') if l.strip()]
    err = 0
    for g, n, en, it in righe:
        tab = 84 if g == '1/2' else 84 + int(g)
        c = e.cell(tab, n)
        t = ''.join(e.text(p) for p in e.paras(c))
        if t != en:
            print(f'  ATTENZIONE grado {g} n. {n}: in tabella «{t}», atteso «{en}»'); err += 1; continue
        e.set_cell(tab, n, it)
    if err: sys.exit(f'ERRORE: {err} nomi non corrispondono')
    e.log.append(('nomi', len(righe), 0)); print('  nomi tradotti:', len(righe))
