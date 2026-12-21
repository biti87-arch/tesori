# Sezione 7: tag (T1-T5)
import re, sys
from collana_xml import RX_EFFETTI
RX_COPPIA = re.compile(r'\[([^\]\[]+)\] (e|o) di \[([^\]\[]+)\]')
def run(e):
    # T1: coppie a parentesi separate -> forma unica
    n = 0
    for p in e.paras():
        for m in RX_COPPIA.finditer(e.text(p)):
            e._rep_p(p, m.group(0), f'[{m.group(1)} {m.group(2)} di {m.group(3)}]'); n += 1
    if n != 9: sys.exit(f'ERRORE: T1 coppie {n} (attese 9)')
    e.log.append(('T1', n, n))
    # T2, T3, T5
    e.rep("[INFLUENZA MENTALE] e [compulsione]", "[INFLUENZA MENTALE e di COMPULSIONE]")
    e.rep("[METAMORFOSI] o [pietrificazione]", "[METAMORFOSI o di PIETRIFICAZIONE]")
    e.rep("un effetto di charme, compulsione o possessione", "un effetto di [CHARME o di COMPULSIONE o di POSSESSIONE]")
    e.rep("quando subisce un Effetto di [PAURA]", "quando subisce un effetto di [PAURA]")
    # T4: tag fuori da «effetto di» in minuscolo
    n = 0
    for p in e.paras():
        t = e.text(p)
        cov = [(m.start(2), m.end(2)) for m in RX_EFFETTI.finditer(t)]
        for m in re.finditer(r'\[[^\]a-z]*[A-Z][^\]a-z]*\]', t):
            if any(a <= m.start() < b for a, b in cov) or t[m.start() - 1] == '/':
                continue
            n += e._rep_p(p, m.group(0), m.group(0).lower()) and 1
    e.log.append(('T4', n, n))
    print('  T4 tag in minuscolo:', n)
