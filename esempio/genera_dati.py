"""Crea una piccola raccolta di attrazioni, utenti e recensioni inventati, in esempio/dati.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. I file hanno la stessa struttura di
quelli veri e contengono apposta alcune copie, in numero noto, così i test possono controllarle.
"""
import csv
import random
import shutil
from pathlib import Path

CARTELLA = Path(__file__).resolve().parent / "dati"

ATTRAZIONI = {
    "Trieste": [("Piazza Esempio", "Points of Interest & Landmarks"), ("Castel Finto", "Castles"),
                ("Museo delle Ipotesi", "Speciality Museums"), ("Molo dei Prototipi", "Piers & Boardwalks"),
                ("Grotta Segnaposto", "Caverns & Caves"), ("Caffè Simulato", "Coffeehouses")],
    "Udine": [("Loggia di Prova", "Architectural Buildings"), ("Laghi Immaginari", "Bodies of Water"),
              ("Spiaggia Fittizia", "Beaches"), ("Zoo Inesistente", "Zoos"),
              ("Cantina del Test", "Wineries & Vineyards"), ("Museo del Dato Mancante", "Art Museums")],
    "Pordenone": [("Diga del Collaudo", "Dams"), ("Duomo di San Campione", "Churches & Cathedrals"),
                  ("Parco delle Bozze", "Parks"), ("Teatro Dimostrativo", "Theaters")],
    "Gorizia": [("Basilica Inventata", "Religious Sites • Churches & Cathedrals"),
                ("Isola Provvisoria", "Beaches"), ("Borgo di Verifica", "Historic Walking Areas"),
                ("Mercato Apparente", "Speciality & Gift Shops")],
}
VUOTA = ("Tour Senza Recensioni", "City Tours")
VISITATORI = 900
RIPETUTE = 12
MESI = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
PESO_MESI = [5, 4, 5, 8, 8, 9, 12, 20, 10, 7, 5, 6]
LINGUE = ["Italian", "English", "German", "Russian", "French"]


def scrivi(percorso, righe):
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with open(percorso, "w", encoding="utf-8", newline="") as f:
        scrittore = csv.DictWriter(f, righe[0].keys(), delimiter=";", lineterminator="\n")
        scrittore.writeheader()
        scrittore.writerows(righe)


def genera(cartella):
    caso = random.Random(42)
    cartella = Path(cartella)
    elenco, codici, luoghi = [], {}, {}

    def aggiungi(nome, categoria, provincia, localita):
        codice = len(elenco) + 1
        codici[nome] = (localita, codice)
        comune = f"Comune_Inventato_Province_of_{provincia}_Friuli_Venezia_Giulia"
        elenco.append({"Name": nome, "Stars": f"{caso.choice([3.5, 4.0, 4.5, 5.0])}", "Reviews": "1,000",
                       "Category": categoria, "Date": "2023-07-20",
                       "Link": f"/Attraction_Review-g{localita}-d{codice}-Reviews-Pagina_Inventata-{comune}.html"})

    for localita, (provincia, voci) in enumerate(ATTRAZIONI.items(), 1):
        luoghi[provincia] = [nome for nome, _ in voci]
        for nome, categoria in voci:
            aggiungi(nome, categoria, provincia, localita)
    aggiungi(*VUOTA, "Trieste", 1)

    recensioni = {}

    def recensione(utente, nome, anno, mese, testo, lingua):
        viaggio = caso.choice(["Couples", "Family", "Friends", "Solo", None])
        recensioni.setdefault((nome, lingua), []).append({
            "Name": utente, "Origin": "Città Inventata", "Contributions": "1",
            "Stars": f"{caso.choices([1, 2, 3, 4, 5], [2, 3, 10, 30, 55])[0]}.0", "Title": "Titolo inventato",
            "Text": testo, "Type Travel": f"{MESI[mese - 1]} {anno}" + (f" • {viaggio}" if viaggio else ""),
            "Written": f"Written {MESI[mese - 1]} 1, {anno}", "Language": lingua, "Address": "None",
            "Date Scrape": "2023-07-20"})

    province = list(ATTRAZIONI)
    n = 0
    for v in range(VISITATORI):
        anno = caso.choices(range(2012, 2023), [2, 4, 6, 12, 17, 14, 12, 9, 4, 3, 4])[0]
        mese = caso.choices(range(1, 13), PESO_MESI)[0]
        lingua = caso.choices(LINGUE, [80, 9, 6, 3, 2])[0]
        provincia = caso.choices(province, [45, 35, 10, 10])[0]
        scelti = caso.sample(luoghi[provincia], caso.choice([1, 1, 2, 3]))
        if caso.random() < 0.15:
            scelti.append(caso.choice(luoghi[caso.choice([p for p in province if p != provincia])]))
        for nome in scelti:
            n += 1
            recensione(f"utente_inventato_{v:04d}", nome, anno, mese,
                       f"Testo inventato numero {n}: serve solo a provare il programma.", lingua)
    # La stessa pagina letta due volte: tutte le recensioni compaiono di nuovo.
    for v in range(RIPETUTE):
        for _ in range(2):
            recensione(f"utente_ripetuto_{v:02d}", "Cantina del Test", 2018, 5, f"Recensione ripetuta {v}.", "Italian")

    shutil.rmtree(cartella / "ThingsToDo", ignore_errors=True)
    shutil.rmtree(cartella / "ReviewsThingsToDo", ignore_errors=True)
    scrivi(cartella / "ThingsToDo" / "Attractions.csv", elenco)
    for (nome, lingua), righe in recensioni.items():
        localita, codice = codici[nome]
        scrivi(cartella / "ReviewsThingsToDo" / f"g{localita}" / f"d{codice}-{lingua}.csv", righe)


if __name__ == "__main__":
    genera(CARTELLA)
    print(f"Creata {CARTELLA}")
