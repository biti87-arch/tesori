# Sezione 1: regole della Collana (R1-R18)
def run(e):
    e.rep("e i suoi Punti Ferita non possono scendere sotto –5 per effetto di un singolo attacco (il danno eccedente va perduto).",
          ", e un singolo attacco non può portare i suoi Punti Ferita sotto 1 (il danno eccedente va perduto).")
    e.rep("Quando un attacco porta i Punti Ferita del portatore sotto 0,", "Quando un attacco porta a 0 i Punti Ferita del portatore,")
    e.rep("il portatore può rendersi invisibile alle creature di quel tipo, eludendo",
          "il portatore diventa invisibile alle sole creature di quel tipo, come con Svanire, eludendo")
    e.rep("Anello dell'invisibilità", "Anello dello svanire", n=2)
    e.rep("Lentezza (3°), Velocità (3°), Stasi", "Lentezza (3°), Velocità (4°), Stasi")
    e.rep("concentrazione (CD 15 + livello dell'incantesimo)", "concentrazione (CD 12 + il doppio del livello dell'incantesimo)")
    e.rep("(una pergamena, un libro degli incantesimi), come se lo conoscesse o lo avesse preparato.",
          "(una pergamena, un tomo, un'iscrizione), come se lo conoscesse.")
    e.rep("2 ore di riposo per preparare incantesimi.", "2 ore di riposo per recuperare i propri slot incantesimo.")
    e.rep("ed è considerato un'arma +1 negli attacchi.", "ed è considerato un'arma magica per superare la riduzione del danno.")
    e.rep("e l'attacco bypassa qualsiasi immunità (eccetto immunità divine). L'arma poi diventa non potenziata per 7 giorni.",
          "e l'attacco supera qualsiasi immunità, tranne quelle concesse direttamente da una divinità. L'arma poi perde tutte le capacità speciali per 7 giorni.")
    e.rep("ferma un'emorragia lieve come una prova riuscita di Professione (cerusico) CD 15.", "ferma un'emorragia lieve, come una prova riuscita di Professione (cerusico).")
    e.rep("di una ferita grave, come una prova riuscita di Professione (cerusico) CD 15.", "di una ferita grave, come una prova riuscita di Professione (cerusico).")
    e.rep("l'emorragia si ferma subito, come con una prova riuscita di Professione (cerusico) CD 15.", "l'emorragia si ferma subito, come con una prova riuscita di Professione (cerusico).")
    e.rep("Questo sanguinamento si cumula con altri.", "Questo sanguinamento si cumula con altri e si ferma con una prova di Professione (cerusico) CD 10, con una prova di Sopravvivenza CD 15 o con una cura magica.")
    e.rep("se si trova entro 1,5 km, viene teletrasportato", "se si trova entro 120 m, viene teletrasportato")
    e.rep("se il luogo legato è entro 1,5 km, il portatore vi si teletrasporta come con Fuga,", "se il luogo legato è entro 120 m, il portatore vi si teletrasporta come con Porta dimensionale,")
    e.rep("Acrobazia o Conoscenze (piani).", "Acrobazia o Conoscenze (proibite).", n=3)
    for m in ['Sbilanciare', 'Spingere', 'Spezzare', 'Travolgere', 'Disarmare', 'Lottare']:
        e.rep(f"+2 a {m}, -2 CMD contro {m}.", f"+2 alla BMC per {m}, -2 alla DMC contro {m}.")
    e.rep(", e dall'8° livello anche Forma parassitica II, se il manuale delle Forme Selvatiche prevede forme di parassita.",
          ", e dall'8° livello anche Forma parassitica II.")
