# Sezione 8: lingua e refusi
import re
from eng import q
def run(e):
    e.rep("non però ottengono tale aumento", "però non ottengono tale aumento")
    e.rep("Meno di 50-200", "Meno di 200")
    e.rep("Ogni tier corrisponde", "Ogni grado corrisponde", n=2)
    e.rep("Seeding: quando compare", "Ritrovamento: quando compare")
    e.rep("consegna un incantesimo o una capacità magica con un attacco in mischia con l'arma. Minimo:",
          "consegna un incantesimo o una capacità magica con un attacco in mischia con l'arma, ottiene i seguenti bonus. Minimo:")
    e.rep("ha il 25% di essere deviato", "ha il 25% di probabilità di essere deviato")
    e.rep("Attivo finché lo scudo è sollevato o dopo 5 round.", "Attivo finché lo scudo è sollevato, per un massimo di 5 round.")
    e.rep("le manovre di Lotta e gli attacchi di Inghiottire", "le manovre di Lottare e gli attacchi di Inghiottire")
    e.rep("competenza a Acrobazia e Nuotare.", "competenza ad Acrobazia e Nuotare.", n=2)
    e.rep("(Professione cerusico CD 25", "(Professione (cerusico) CD 25")
    e.rep("Arnesi manufatturieri meravigliosi", "Arnesi manifatturieri meravigliosi", n=2)
    e.rep("o lo obbedisce come al suo signore", "o gli obbedisce come al suo signore")
    e.rep("Bersaglio del vendicatore del vendicatore misterioso", "Bersaglio del vendicatore misterioso")
    e.rep('"Sei morto"', '«Sei morto»', n=4)
    e.rep("etc.)", "ecc.)", n=2)
    e.rep("la posizione della mappa è una debole luce", "la posizione del portatore è una debole luce")
    e.rep("Mentre è attiva mappa da sola", "Mentre è attiva, mappa da sola")
    e.rep("Stendardo del signore (crociate): Santificare*.", "Stendardo del signore (crociate): Consente di lanciare Santificare una volta al giorno.")
    # nomi in tabella
    for a, b in [("Guanti della Riposizione (Gloves of Storing)", "Guanti della riposizione"),
                 ("Corda per Intralciare (Rope of Entanglement)", "Corda per intralciare"),
                 ("Buco Portatile (Portable Hole)", "Buco portatile"),
                 ("Mantello dello Spostamento Maggiore (Cloak of Displacement, Major)", "Mantello dello spostamento maggiore"),
                 ("Veste dell'Arcimago (Robe of the Archmagi)", "Veste dell'arcimago"),
                 ("Cubo di Forza (Cube of Force)", "Cubo di forza"),
                 ("Sfera Annientatrice (Sphere of Annihilation)", "Sfera dell'annientamento"),
                 ("Sfera annientatrice", "Sfera dell'annientamento"),
                 ("Torque dell'ira Sanguinosa", "Torque dell'ira sanguinosa"),
                 ("Verga dell'Equilibrio", "Verga dell'equilibrio"),
                 ("Phoenix cloak*", "Mantello della fenice*"),
                 ("16 · Phoenix cloak (Phoenix cloak):", "16 · Mantello della fenice:")]:
        e.rep(a, b)
    # migliaia con il punto nelle tabelle delle pietre ioun (T51-T59)
    n = 0
    for i in range(49, 61):
        for p in e.paras(e.tab(i)):
            for m in set(re.findall(r'(?<![\d.])\d{4,}(?= mo)', e.text(p))):
                e._rep_p(p, m + ' mo', f'{int(m):,}'.replace(',', '.') + ' mo'); n += 1
    e.log.append(('migliaia', n, n)); print('  migliaia:', n)
