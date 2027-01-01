"""Legge dal database le attrazioni e le loro recensioni.

Il database SQLite ha due tabelle, `attrazioni` e `recensioni`. La colonna `copia` vale 1 quando la stessa
recensione era già stata raccolta: le copie non vengono lette.
"""
import csv
import sqlite3
from pathlib import Path
from typing import NamedTuple

# Se un'attrazione ha più categorie vince il tipo più specifico, cioè il primo di questo elenco.
TIPI = [
    "Musei", "Luoghi di culto", "Divertimento e zoo", "Mare e spiagge", "Natura e montagna",
    "Enogastronomia e locali", "Tour e trasporti", "Eventi e cultura", "Sport e benessere",
    "Shopping", "Patrimonio storico", "Piazze e vie", "Altro",
]
PROVINCE = ["Trieste", "Udine", "Pordenone", "Gorizia"]
# Prima del 2012 le recensioni sono poche. La raccolta è di luglio 2023: l'ultimo mese completo è giugno.
PRIMO_ANNO, ULTIMO_ANNO, ULTIMO_MESE = 2012, 2023, 6


class Attrazione(NamedTuple):
    provincia: str
    tipo: str


class Recensione(NamedTuple):
    attrazione: int
    trieste: bool
    anno: int
    mese: int
    utente: str | None
    lingua: str
    viaggio: str | None
    provenienza: str | None


def leggi_config(cartella):
    cartella = Path(cartella)
    with open(cartella / "tipi_visita.csv", encoding="utf-8", newline="") as f:
        tipi = {r["categoria_tripadvisor"]: r["tipo"] for r in csv.DictReader(f)}
    with open(cartella / "correzioni.csv", encoding="utf-8", newline="") as f:
        correzioni = {int(r["codice"]): r["tipo"] for r in csv.DictReader(f)}
    if sconosciuti := (set(tipi.values()) | set(correzioni.values())) - set(TIPI):
        raise ValueError(f"tipi di visita non previsti: {sorted(sconosciuti)}")
    return tipi, correzioni


def leggi_nomi(cartella):
    """I soli luoghi che l'articolo può nominare."""
    with open(Path(cartella) / "nomi.csv", encoding="utf-8", newline="") as f:
        return {int(r["codice"]): r["nome"] for r in csv.DictReader(f)}


def tipo_di_visita(categoria, tipi):
    trovati = [tipi[c.strip()] for c in (categoria or "").split("•") if c.strip() in tipi]
    return min(trovati, key=TIPI.index) if trovati else "Altro"


def leggi(database, tipi, correzioni):
    """Restituisce ({id: Attrazione}, [Recensione]). Le attrazioni senza una provincia certa sono escluse."""
    # Sola lettura: il database originale non può essere modificato per errore.
    connessione = sqlite3.connect(f"{Path(database).resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    try:
        attrazioni = {
            id_: Attrazione(provincia, correzioni.get(id_) or tipo_di_visita(categoria, tipi))
            for id_, provincia, categoria in connessione.execute("SELECT id, provincia, categoria FROM attrazioni")
            if provincia in PROVINCE}
        righe = connessione.execute(
            "SELECT attrazione_id, anno_visita, mese_visita, utente, lingua, tipo_viaggio, provenienza FROM recensioni "
            "WHERE copia = 0 AND (anno_visita BETWEEN ? AND ? OR (anno_visita = ? AND mese_visita <= ?)) ORDER BY id",
            (PRIMO_ANNO, ULTIMO_ANNO - 1, ULTIMO_ANNO, ULTIMO_MESE))
        recensioni = [Recensione(r[0], attrazioni[r[0]].provincia == "Trieste", *r[1:])
                      for r in righe if r[0] in attrazioni]
    finally:
        connessione.close()
    return attrazioni, recensioni
