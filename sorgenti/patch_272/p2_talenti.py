# Sezione 2: talenti del Vol. 5 (A1-A4)
from eng import set_rows
V1 = ['barometrici', 'brillanti', 'con portata', 'concentrati', 'della maledizione latente', 'dirompenti', 'disastrosi', 'durevoli',
      'ectoplasmatici', 'elementali', 'estesi', 'furiosi', 'gelidi', 'ingranditi', 'intensificati', 'penetranti', 'rimbalzanti',
      'sbilancianti', 'selettivi', 'silenziosi', 'solari', 'tenaci']
V2 = ['autoritari', 'barcollanti', 'brucianti', 'concussivi', 'consacrati', 'debilitanti', 'induttivi', 'oculari', 'ombratili',
      'persistenti', 'potenziati', 'ricercanti', 'spaventosi', 'tanatopici', 'tonanti', 'traumatici', 'trenodici', 'verdeggianti']
def run(e):
    e.rep("aggiungi 12 al d12; risultato 1–24)", "aggiungi 12 al d12; risultato 1–22, con 23–24 ritira)")
    set_rows(e, 8, ['Incantesimi ' + v for v in V1])
    e.rep("Verga +2 (tira 1d20: con 18–20 ritira)", "Verga +2 (tira 1d20: con 19–20 ritira)")
    set_rows(e, 9, ['Incantesimi ' + v for v in V2])
    e.rep("influenzata da Robustezza.", "influenzata da Resistenza fisica.", n=2)
    e.rep("Robustezza (talento)", "Resistenza fisica (talento)", n=2)
    e.rep("Vigilanza (talento).", "Allerta (talento).")
    e.rep("+5 Cavalcare e Rapidità (come il talento) per la cavalcatura.", "+5 Cavalcare e Agile (come il talento) per la cavalcatura.")
    e.rep("il tratto razziale Fortuna degli halfling o il talento Fortuna adattabile la usa", "il tratto razziale Fortuna degli halfling la usa")
