"""Legge i CSV raccolti, converte i campi, assegna tipo e provincia e toglie le recensioni doppie.

Struttura attesa della cartella dei dati:
    ThingsToDo/<elenco>.csv                        attrazioni: nome, voto, recensioni, categoria, link
    ReviewsThingsToDo/<località>/<attrazione>-<lingua>.csv     recensioni di un'attrazione in una lingua
"""
import csv
import re
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

# Se un'attrazione ha più categorie vince il tipo più specifico, cioè il primo di questo elenco.
TIPI = [
    "Musei", "Luoghi di culto", "Divertimento e zoo", "Mare e spiagge", "Natura e montagna",
    "Enogastronomia e locali", "Tour e trasporti", "Eventi e cultura", "Sport e benessere",
    "Shopping", "Patrimonio storico", "Piazze e vie", "Altro",
]
PROVINCE = ["Trieste", "Udine", "Pordenone", "Gorizia", "Non indicata"]
MESI = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# Il 2023 si ferma a luglio: confrontarlo con anni interi darebbe trend e stagioni sbagliati.
PRIMO_ANNO, ULTIMO_ANNO = 2012, 2022


@dataclass(frozen=True)
class Attrazione:
    id: int
    nome: str
    categoria: str
    tipo: str
    provincia: str
    voto: float | None
    recensioni_dichiarate: int | None


@dataclass(frozen=True)
class Recensione:
    attrazione: int
    utente: str | None
    testo: str
    anno: int | None
    mese: int | None
    voto: int
    viaggio: str | None
    lingua: str

    @property
    def nel_periodo(self):
        return self.anno is not None and PRIMO_ANNO <= self.anno <= ULTIMO_ANNO


def pulisci(valore):
    """I campi mancanti sono salvati come 'None', 'NONE' o stringa vuota."""
    testo = (valore or "").strip()
    return None if testo.lower() in ("", "none") else testo


def intero(valore):
    """'8,739' -> 8739: i numeri sono scritti all'inglese."""
    testo = pulisci(valore)
    return int(testo.replace(",", "")) if testo else None


def visita(valore):
    """'Aug 2011 • Couples' -> (2011, 8, 'Couples'). Le parti assenti diventano None."""
    anno = mese = viaggio = None
    for parte in map(str.strip, (pulisci(valore) or "").split("•")):
        data = re.fullmatch(r"([A-Z][a-z]{2}) (\d{4})", parte)
        if data and data[1] in MESI:
            anno, mese = int(data[2]), MESI.index(data[1]) + 1
        elif parte:
            viaggio = parte
    return anno, mese, viaggio


def codici(link):
    """Estrae i codici di località e attrazione: '...-g187813-d602729-Reviews-...' -> (187813, 602729)."""
    trovati = re.search(r"-g(\d+)-d(\d+)-", link)
    return (int(trovati[1]), int(trovati[2])) if trovati else None


def provincia_dal_link(link):
    """I link lunghi sono troncati ('Province_of_Udi'): si accetta l'inizio se indica una sola provincia."""
    trovata = re.search(r"Province_of_([A-Za-z]+)", link)
    if not trovata:
        return None
    possibili = [p for p in PROVINCE[:4] if p.startswith(trovata[1])]
    return possibili[0] if len(possibili) == 1 else None


def leggi_config(cartella):
    cartella = Path(cartella)
    with open(cartella / "tipi_visita.csv", encoding="utf-8", newline="") as f:
        tipi = {r["categoria_tripadvisor"]: r["tipo"] for r in csv.DictReader(f)}
    with open(cartella / "correzioni.csv", encoding="utf-8", newline="") as f:
        correzioni = {int(r["codice"]): r["tipo"] for r in csv.DictReader(f)}
    sconosciuti = (set(tipi.values()) | set(correzioni.values())) - set(TIPI)
    if sconosciuti:
        raise ValueError(f"tipi di visita non previsti: {sorted(sconosciuti)}")
    return tipi, correzioni


def tipo_di_visita(categoria, tipi):
    trovati = [tipi[c.strip()] for c in categoria.split("•") if c.strip() in tipi]
    return min(trovati, key=TIPI.index) if trovati else "Altro"


def leggi(cartella, tipi, correzioni):
    """Restituisce attrazioni e recensioni. Le attrazioni presenti in più elenchi contano una volta."""
    cartella = Path(cartella)
    attrazioni = leggi_attrazioni(cartella / "ThingsToDo", tipi, correzioni)
    recensioni = leggi_recensioni(cartella / "ReviewsThingsToDo")
    ignote = {r.attrazione for r in recensioni} - attrazioni.keys()
    if ignote:
        warnings.warn(f"{len(ignote)} attrazioni recensite non sono in nessun elenco e vengono scartate", stacklevel=2)
        recensioni = [r for r in recensioni if r.attrazione not in ignote]
    return attrazioni, recensioni


def leggi_attrazioni(cartella, tipi, correzioni):
    righe, province = {}, defaultdict(Counter)
    # "Attractions" è l'elenco generale: va letto per primo, gli altri aggiungono solo ciò che manca.
    for percorso in sorted(cartella.glob("*.csv"), key=lambda p: (not p.name.startswith("Attractions"), p.name)):
        with open(percorso, encoding="utf-8", newline="") as f:
            for riga in csv.DictReader(f, delimiter=";"):
                trovati = codici(riga["Link"])
                if trovati:
                    localita, attrazione = trovati
                    righe.setdefault(attrazione, (localita, riga))
                    provincia = provincia_dal_link(riga["Link"])
                    if provincia:
                        province[localita][provincia] += 1

    attrazioni = {}
    for id_, (localita, riga) in righe.items():
        nota = province.get(localita)
        categoria, voto = pulisci(riga["Category"]) or "", pulisci(riga["Stars"])
        attrazioni[id_] = Attrazione(
            id_, riga["Name"].strip(), categoria, correzioni.get(id_) or tipo_di_visita(categoria, tipi),
            nota.most_common(1)[0][0] if nota else "Non indicata",
            float(voto) if voto else None, intero(riga["Reviews"]))
    return attrazioni


def leggi_recensioni(cartella):
    recensioni = []
    for percorso in sorted(cartella.glob("*/*.csv")):
        attrazione, lingua = percorso.stem.split("-", 1)
        with open(percorso, encoding="utf-8", newline="") as f:
            for riga in csv.DictReader(f, delimiter=";"):
                anno, mese, viaggio = visita(riga["Type Travel"])
                recensioni.append(Recensione(
                    int(attrazione[1:]), pulisci(riga["Name"]), riga["Text"], anno, mese,
                    int(float(riga["Stars"])), viaggio, lingua))
    return recensioni


def togli_ripetute(recensioni):
    """La stessa pagina a volte è stata letta due volte: stesso utente, stessa attrazione, stesso testo."""
    return list({(r.attrazione, r.utente, r.testo): r for r in reversed(recensioni)}.values())[::-1]
