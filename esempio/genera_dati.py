"""Crea un database di attrazioni, utenti e recensioni inventati, in esempio/dati/recensioni.db.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. Ha la stessa struttura di quello vero e contiene
apposta, in numero noto, copie, recensioni fuori periodo e un'attrazione senza provincia: così i test li controllano.
"""
import random
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "dati" / "recensioni.db"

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
VISITATORI = 6000
COPIE = 12
FUORI_PERIODO = [(2011, 8), (2023, 7), (None, None)]
PESO_ANNI = [2, 4, 6, 12, 17, 14, 12, 9, 4, 3, 4, 2]
PESO_MESI = [5, 4, 5, 8, 8, 9, 12, 20, 10, 7, 5, 6]


def genera(percorso):
    caso = random.Random(42)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.unlink(missing_ok=True)

    luoghi, attrazioni = {}, []
    for provincia, voci in ATTRAZIONI.items():
        for nome, categoria in voci:
            attrazioni.append((len(attrazioni) + 1, nome, provincia, categoria))
            luoghi.setdefault(provincia, []).append(len(attrazioni))
    senza_provincia = len(attrazioni) + 1
    attrazioni.append((senza_provincia, "Luogo Senza Provincia", None, "City Tours"))

    recensioni = []
    for v in range(VISITATORI):
        anno = caso.choices(range(2012, 2024), PESO_ANNI)[0]
        mese = caso.randint(1, 6) if anno == 2023 else caso.choices(range(1, 13), PESO_MESI)[0]
        provincia = caso.choices(list(luoghi), [45, 35, 10, 10])[0]
        lingua = caso.choices(["Italian", "English", "German"], [80, 12, 8])[0]
        viaggio = caso.choice(["In coppia", "In famiglia", "Con amici", "Da solo", None])
        origine = caso.choice(["Trieste, Italy", "Città Inventata", None])
        for luogo in caso.sample(luoghi[provincia], caso.choice([1, 1, 2, 3])):
            recensioni.append((luogo, f"utente_inventato_{v:04d}", origine, anno, mese, viaggio, lingua, 0))
    copia = (1, "utente_inventato_copia", None, 2018, 5, None, "Italian", 1)
    altre = [(1, "utente_inventato_fuori", None, anno, mese, None, "Italian", 0) for anno, mese in FUORI_PERIODO]
    recensioni += [copia] * COPIE + altre
    recensioni.append((senza_provincia, "utente_inventato_altrove", None, 2018, 5, None, "Italian", 0))

    connessione = sqlite3.connect(percorso)
    try:
        connessione.execute("CREATE TABLE attrazioni (id INTEGER PRIMARY KEY, nome TEXT, provincia TEXT, "
                            "categoria TEXT)")
        connessione.execute("CREATE TABLE recensioni (id INTEGER PRIMARY KEY, attrazione_id INTEGER, utente TEXT, "
                            "provenienza TEXT, anno_visita INTEGER, mese_visita INTEGER, tipo_viaggio TEXT, "
                            "lingua TEXT, copia INTEGER)")
        connessione.executemany("INSERT INTO attrazioni VALUES (?, ?, ?, ?)", attrazioni)
        connessione.executemany(
            "INSERT INTO recensioni (attrazione_id, utente, provenienza, anno_visita, mese_visita, tipo_viaggio, "
            "lingua, copia) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", recensioni)
        connessione.commit()
    finally:
        connessione.close()


if __name__ == "__main__":
    genera(DATABASE)
    print(f"Creato {DATABASE}")
