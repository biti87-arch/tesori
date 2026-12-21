# Sezione 6: incongruenze (I1-I16)
import copy
from eng import q, set_rows, add_row, _set_cell_text
OD, OP = "Oggetto difensivo", "Oggetto di potenziamento"
CR2 = "Cristallo di potenziamento di grado 2 (tira d% sulla tabella Cristalli di potenziamento, Grado 2)"

def intestazione_gioielli(e, n):
    tr = e.rows(n)[0]
    tcs = tr.findall(q('tc'))
    if len(tcs) != 4: raise SystemExit(f'ERRORE: intestazione T{n} con {len(tcs)} celle')
    nuovo = copy.deepcopy(tcs[0]); tcs[0].addprevious(nuovo)
    larg = ['500', '1600', '900', '6000', '1000']
    for tc, w, t in zip(tr.findall(q('tc')), larg, ['N', 'Gioiello', 'Costo', 'Effetto (1/giorno)', 'CD / h']):
        tc.find(q('tcPr')).find(q('tcW')).set(q('w'), w)
        _set_cell_text(e, tc, t)
    e.log.append((f'T{n} intestazione', 5, 0))

def run(e):
    # I1 + I15 tabelle dei gradi (T84 = grado 1/2, T84+g = grado g)
    G = lambda g: 84 + g
    for g, num, v in [(8, 76, OD), (8, 77, OP), (10, 53, OD),
                      (2, 62, CR2), (2, 26, CR2), (2, 92, CR2), (4, 57, OD), (6, 27, OD), (6, 18, OD), (9, 78, OD),
                      (11, 37, OD), (11, 68, OP), (12, 12, OD), (12, 78, OP), (12, 85, OD), (17, 20, OP)]:
        e.set_cell(G(g), num, v)
    add_row(e, G(10), 188, ['189', OP])
    add_row(e, G(13), 185, ['186', OD])
    add_row(e, G(13), 186, ['187', OP])
    e.rep("Grado 10 (5.801-7.500 mo) (tira 1–188)", "Grado 10 (5.801-7.500 mo) (tira 1–189)")
    e.rep("Grado 13 (13.001-17.000 mo) (tira 1–185)", "Grado 13 (13.001-17.000 mo) (tira 1–187)")
    # I2, I3 gioielli
    intestazione_gioielli(e, 45); intestazione_gioielli(e, 46)
    for num in (1, 7, 8, 9, 10, 12, 14):
        e.set_cell(45, num, "45 mo", col=2)
    # I4-I7
    e.rep("Fionda stordente (Stunshot sling): Fionda, 5.800 mo.", "Fionda stordente (Stunshot sling): Fionda, 5.810 mo.")
    e.rep("Freccia dell'oscurità: Munizione (freccia), 40 mo.", "Freccia dell'oscurità: Munizione (freccia), 55 mo.")
    e.rep("Freccia di rampicanti: Munizione (freccia), 40 mo.", "Freccia di rampicanti: Munizione (freccia), 55 mo.")
    e.rep("Bastone ferrato, 5.200 mo. Randello perfetto;", "Bastone ferrato, 5.200 mo. Bastone ferrato perfetto;")
    e.rep("Guanti d'arme chiodati, 6.604 mo.", "Guanti d'arme chiodati, 6.610 mo.")
    # I8
    e.rep("le capacità proprie dell'oggetto non contano per il tetto di Sintonia; le CD indicate sono definitive.",
          "le capacità proprie dell'oggetto non contano per il tetto di Sintonia; le CD indicate sono definitive. Per armi, armature e scudi il grado tiene conto della potenza dell'oggetto originale, bonus di potenziamento compreso: il prezzo indicato, che non lo comprende, può quindi essere più basso dell'intervallo del grado.",
          ctx="Valgono le regole comuni delle Schede degli oggetti MIC")
    # I9-I14
    e.rep("4-6 DV muoiono se falliscono; 6+ DV subiscono", "4-6 DV muoiono se falliscono; 7+ DV subiscono")
    e.rep("Bonus +2 / +5 / +5 alla CA contro gli attacchi a distanza.", "Bonus di deviazione +2 / +4 / +5 alla CA contro gli attacchi a distanza.")
    e.rep("un livello negativo permanente a qualsiasi creatura malvagia", "un livello negativo a qualsiasi creatura malvagia")
    e.rep("Lo scudo resta inattivo fino al successivo riposo.", "Lo scudo resta inattivo fino alla settimana successiva.")
    e.rep("creatura scossa/spaventata, la rende", "creatura scossa/spaventata/in preda al panico, la rende")
    e.rep("Il portatore ottiene +5 contro manovre di", "Il portatore ottiene +5 alla DMC contro manovre di")
    e.rep(" Non funziona contro le creature immuni al sanguinamento (i danni normali si applicano comunque).", "")
    e.rep("se riesce a Sbilanciare uno di loro, può spingerlo", "se riesce a Trascinare uno di loro, può spingerlo")
    e.set_cell(106, 14, "Sciabola dentata", old="Spada dentata")
    e.rep("Scudo dello sterminatore di dragoni", "Scudo dello sterminatore di draghi", n=2)
    # I16
    e.rep("+4 morale ai tiri per colpire e +6 ai danni", "+4 morale ai tiri per colpire e ai danni")
    e.rep("Come azione standard, il portatore studia una creatura entro 18 m", "Come azione di movimento, il portatore studia una creatura entro 18 m")
    e.rep("Gli attacchi a distanza entro 1,5 m dal portatore sono deviati", "Gli attacchi a distanza entro 9 m dal portatore sono deviati")
    e.set_cell(46, 9, "22 / 30", col=4)
