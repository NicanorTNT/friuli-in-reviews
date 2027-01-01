"""Frasi dell'articolo. I numeri vengono dai risultati; `verifica` ferma tutto se una conclusione non è più vera."""

# Notti dei turisti a Trieste, maggio-agosto 2022 rispetto a maggio-agosto 2019. Dato della Regione, riportato da
# TriesteAllNews (18 ottobre 2022) e Telefriuli (17 ottobre 2022): i link sono nell'articolo.
NOTTI = 13.3

SEGNAPOSTO = ("__SOMMARIO__", "__INIZIO__", "__PIANO__", "__GRADINO__", "__DOPO__", "__TURISTI__", "__SOSPETTI__",
              "__TIPI__", "__SIMBOLI__", "__FAMA__", "__ATTESA__", "__OVUNQUE__", "__TIENE__", "__FINE__")


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più «{conclusione}»: aggiorna testi.py")


def intero(n):
    return f"{n:,.0f}".replace(",", ".")


def virgola(x):
    return f"{x:.1f}".replace(".", ",")


def frasi(r):
    q = {nome: valore for nome, _, _, valore in r["tempo"]}
    prima, dopo, persi = r["prima"], r["dopo"], r["prima"] - r["dopo"]
    piano = [q[str(a)] for a in range(2015, 2020)]
    basso = [q["mar-dic 2020"], q["2021"], q["2022"]]
    verifica(q["2012"] > q["2013"] > q["2014"] > q["2015"], "all'inizio Trieste scende un po' ogni anno")
    verifica(max(piano) - min(piano) < 3, "dal 2015 al 2019 la quota è stabile")
    cali = r["province_2016_2019"].values()
    verifica(max(cali) - min(cali) < 5, "prima della pandemia le province calano allo stesso modo")
    verifica(q["gen-feb 2020"] > 43 and max(basso) < 34, "il gradino è a marzo 2020")
    verifica(r["margini"]["prima"][0] > r["margini"]["dopo"][1] + 5, "il gradino non è un caso")
    verifica(max(basso) < q["gen-giu 2023"] < r["primo_semestre_2017_2019"] - 5, "nel 2023 recupera in parte")

    estate = r["estate"]
    verifica(estate["Trieste"] < estate["Resto"] - 5, "d'estate Trieste perde più recensioni del resto")
    s = r["spiegazioni"]
    leggere = [v for nome, v in s.items() if nome != "Il tipo di luogo"]
    verifica(max(leggere) <= 1.5, "lingua, mese, provenienza e compagnia spiegano poco")
    verifica(2 * max(leggere) < s["Il tipo di luogo"] < persi / 3, "il tipo di luogo spiega una parte")

    due = r["punti_persi"][:2]
    verifica([nome for nome, _ in due] == ["Piazza Unità d'Italia", "Castello di Miramare"], "i due simboli")
    somma = sum(p for _, p in due)
    verifica(somma > 0.55 * persi, "due luoghi fanno più di metà del calo")
    for lato in (0, 1):
        cali = [riga[lato] for riga in r["notorieta"]]
        verifica(max(cali[1:]) < cali[0] - 8 and cali[-1] == min(cali), "i luoghi noti hanno perso di più")
    verifica(all(trieste < altrove for altrove, trieste in r["notorieta"]), "Trieste perde di più a ogni livello")
    famosi = r["primi_due"]
    altri = max(v for provincia, v in famosi.items() if provincia != "Trieste")
    verifica(famosi["Trieste"] > 1.8 * altri, "Trieste viveva dei suoi simboli")
    spiegati = prima - r["attesa"]
    verifica(0.3 * persi < spiegati < 0.45 * persi, "la notorietà spiega poco più di un terzo")
    peggio = [tipo for tipo, (altrove, trieste) in r["tipi"].items() if trieste < altrove]
    verifica(len(peggio) == 11 and "Tour e trasporti" not in peggio, "Trieste perde di più in 11 tipi su 13")
    prima_senza, dopo_senza = r["senza_simboli"]
    verifica(prima_senza - dopo_senza > 7, "il calo c'è anche senza i simboli")
    verifica(r["tipi"]["Tour e trasporti"][1] > -20 and r["cali"]["Kleine Berlin"] > -45, "chi ha tenuto")

    return dict(zip(SEGNAPOSTO, (
        f"Fino a febbraio 2020 quasi metà delle recensioni sul Friuli-Venezia Giulia parlava di Trieste. Da marzo ne "
        f"parla circa una su tre. Ho cercato il motivo in {intero(r['recensioni'])} recensioni.",
        f"Nel 2012 Trieste vale {q['2012']:.0f} recensioni su 100. Poi scende un po' ogni anno, perché le recensioni "
        "sul resto della regione crescono più in fretta.",
        f"Dal 2015 al 2019 non si muove quasi più: sempre tra {min(piano):.0f} e {max(piano):.0f}. Le recensioni "
        "calano già, ma in tutte le province quasi allo stesso modo.",
        f"A gennaio e febbraio 2020 è ancora tutto normale: {q['gen-feb 2020']:.0f}. Da marzo a dicembre si scende a "
        f"{q['mar-dic 2020']:.0f}, in un colpo solo.",
        f"Passata l'emergenza, Trieste non torna dov'era. Nel 2023 risale a {q['gen-giu 2023']:.0f}, ma nei primi sei "
        f"mesi del 2017-2019 era a {r['primo_semestre_2017_2019']:.0f}.",
        f"La spiegazione più ovvia è che a Trieste non ci vada più nessuno. È sbagliata. Tra maggio e agosto 2022 i "
        f"turisti hanno passato a Trieste il {virgola(NOTTI)}% di notti in più rispetto al 2019. Negli stessi mesi le "
        f"recensioni sulla provincia sono calate del {-estate['Trieste']:.0f}%.",
        f"Tra il 2017-2019 e il 2020-2022 Trieste perde {virgola(persi)} punti. Forse sono spariti gli stranieri, o le "
        "gite d'inverno, o le recensioni di chi abita lì. Ho controllato: nessuno di questi cambiamenti spiega più "
        "di un punto e mezzo.",
        f"Il tipo di luogo conta di più, {virgola(s['Il tipo di luogo'])} punti. Si recensiscono meno piazze e "
        "monumenti, che a Trieste abbondano, e più locali e tour. Ma anche così resta fuori il grosso.",
        f"Bisogna guardare i singoli luoghi. Piazza Unità e Miramare, da soli, fanno {virgola(somma)} dei "
        f"{virgola(persi)} punti persi.",
        "È successo in tutta la regione: i luoghi famosi hanno perso più recensioni di quelli poco noti. A Trieste i "
        f"due più famosi facevano da soli {famosi['Trieste']:.0f} recensioni su 100, nelle altre province al massimo "
        f"{altri:.0f}.",
        f"Se i luoghi di Trieste avessero perso quanto quelli altrettanto noti del resto della regione, la città "
        f"sarebbe scesa a {virgola(r['attesa'])}. È scesa a {virgola(dopo)}. La fama spiega quindi "
        f"{virgola(spiegati)} punti su {virgola(persi)}.",
        f"Il resto è un calo diffuso. Trieste perde più delle altre province con i luoghi piccoli e con quelli "
        f"grandi, e in {len(peggio)} tipi di luogo su {len(r['tipi'])}. Anche senza i due simboli passa da "
        f"{virgola(prima_senza)} a {virgola(dopo_senza)}.",
        f"Qualcosa ha tenuto. I tour e i trasporti di Trieste hanno perso solo il "
        f"{-r['tipi']['Tour e trasporti'][1]:.0f}% delle recensioni. La Kleine Berlin, i rifugi antiaerei sotto la "
        f"città, il {-r['cali']['Kleine Berlin']:.0f}%, contro l'{-r['cali'][due[0][0]]:.0f}% di Piazza Unità.",
        "Trieste perde peso perché con la pandemia si è smesso di raccontarla, soprattutto nei suoi luoghi più "
        "famosi. Non perché si sia smesso di andarci.",
    ), strict=True))


def frasi_esempio(_):
    """Con dati inventati non c'è nessuna conclusione da trarre."""
    return dict.fromkeys(SEGNAPOSTO, "Con i dati reali qui compare un'osservazione.")
