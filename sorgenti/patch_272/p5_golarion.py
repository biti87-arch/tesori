# Sezione 5: Golarion, D&D, Warhammer (G1-G5)
def run(e):
    e.rep("Boccale di Cayden", "Boccale del brindisi")
    e.rep("Spore di squig", "Spore di fungo ipnotico")
    e.rep("Grasso di Beholder d'Acqua", "Grasso di occhio fluttuante d'acqua")
    e.rep("Grasso di Beholder di Caverna", "Grasso di occhio fluttuante di caverna")
    e.rep("(Beholder, Varghoul,", "(occhio fluttuante, Varghoul,")
    # G2 strumenti dei bardi (tabelle e schede)
    e.rep("Fochlucan bandore*", "Bandura dell'apprendista*")
    e.rep("Bandura di Fochlucan (Fochlucan bandore)", "Bandura dell'apprendista")
    e.rep("Mac-fuirmidh cithern", "Cetra del cantore")
    e.rep("Liuto di Doss (Doss lute)", "Liuto del menestrello")
    e.rep("Liuto di Doss", "Liuto del menestrello")
    e.rep("Mandolino di Canaith (Canaith mandolin)", "Mandolino del trovatore")
    e.rep("Mandolino di Canaith", "Mandolino del trovatore")
    e.rep("Anstruth harp", "Arpa del bardo maestro")
    e.rep("Arpa di Ollamh (Ollamh harp)", "Arpa del gran bardo")
    e.rep("Arpa di Ollamh", "Arpa del gran bardo")
    # G3
    e.rep("Ehlonna’s seed pouch*", "Borsa dei semi della foresta*")
    e.rep("Borsa dei semi della foresta (Ehlonna's seed pouch)", "Borsa dei semi della foresta")
    e.rep("Gwaeron’s boots", "Stivali del ramingo")
    # G4, G5: titoli fra parentesi con nomi propri
    for s in ["Gauntlet of Gruumsh", "Tomebound eye of Boccob", "Daern's instant tent", "Gwaeron's belt", "Beholder crown",
              "Distintivo Aspide dell'Ultima Risorsa", "Armatura dell'Assassino Rosso", "Uniforme del Cavaliere dell'Aquila",
              "Lama del Rostland", "Artigli di Leng", "Promessa della Fanciulla", "Elmo della Fanciulla", "Egida della Fanciulla",
              "Panoplia della Fanciulla", "Pugno del Signifer", "Verga del Wayang"]:
        e.rep(f" ({s})", "")
