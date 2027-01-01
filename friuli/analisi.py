"""Riduce le recensioni ai totali dell'articolo, in risultati/friuli.json.

Il file non contiene recensioni né utenti. Sono nominati solo i luoghi scritti in config/nomi.csv.

Uso:
    python -m friuli.analisi --db FILE
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from . import dati

RADICE = Path(__file__).resolve().parent.parent
RISULTATI = RADICE / "risultati" / "friuli.json"

PRIMA, DOPO = (2017, 2018, 2019), (2020, 2021, 2022)
ESTATE = (5, 6, 7, 8)  # maggio-agosto, come nei dati ufficiali sulle notti dei turisti
# Quanto era noto un luogo: recensioni ricevute fino al 2016, cioè prima dei due periodi confrontati.
FINO_AL = 2016
SOGLIE = (20, 100, 500)
MINIMO = 10  # sotto questa soglia un numero potrebbe descrivere poche persone
CAPOLUOGHI = set(dati.PROVINCE)


def quota(recensioni):
    """Recensioni su Trieste ogni 100."""
    return 100 * sum(r.trieste for r in recensioni) / len(recensioni) if recensioni else None


def quota_per_persona(recensioni):
    """Come `quota`, ma ogni persona conta uno per anno, anche se ha recensito molti luoghi."""
    persone = defaultdict(list)
    for i, r in enumerate(recensioni):
        persone[r.utente or i, r.anno].append(r.trieste)
    return 100 * sum(sum(p) / len(p) for p in persone.values()) / len(persone)


def calo(prima, dopo):
    return 100 * (dopo / prima - 1) if prima >= MINIMO else None


def tondo(valore, decimali=1):
    return None if valore is None else round(float(valore), decimali)


def spiega(prima, dopo, chiave):
    """Punti persi solo perché è cambiato il peso dei gruppi (per esempio, meno stranieri).

    È la parte "di composizione" della scomposizione di Kitagawa. Negativo: il cambiamento avrebbe aiutato Trieste.
    """
    gruppi = defaultdict(lambda: ([], []))
    for lato, recensioni in enumerate((prima, dopo)):
        for r in recensioni:
            gruppi[chiave(r)][lato].append(r)
    punti = 0
    for a, b in gruppi.values():
        qa, qb = quota(a or b), quota(b or a)
        punti += (len(a) / len(prima) - len(b) / len(dopo)) * (qa + qb) / 2
    return punti


def provenienza(r):
    if not r.provenienza:
        return "Non indicata"
    citta = r.provenienza.split(",")[0]
    return citta if citta in CAPOLUOGHI else "Altrove"


def classe(n, soglie=SOGLIE):
    return sum(n >= s for s in soglie)


def per_notorieta(recensioni, prima, dopo, soglie=SOGLIE):
    """Calo dei luoghi di Trieste e degli altri, a parità di notorietà, e quota attesa con il calo degli altri."""
    noti = Counter(r.attrazione for r in recensioni if r.anno <= FINO_AL)
    conta = [Counter((classe(noti[r.attrazione], soglie), r.trieste) for r in lato) for lato in (prima, dopo)]
    righe, attese = [], 0
    for c in range(len(soglie) + 1):
        altrove = calo(conta[0][c, False], conta[1][c, False])
        righe.append([tondo(altrove), tondo(calo(conta[0][c, True], conta[1][c, True]))])
        attese += conta[0][c, True] * (1 + (altrove or 0) / 100)
    altri = sum(n for (_, trieste), n in conta[1].items() if not trieste)
    return righe, 100 * attese / (attese + altri)


def primi_due(recensioni):
    """Quante recensioni su 100 riguardano i due luoghi più recensiti."""
    conta = Counter(r.attrazione for r in recensioni)
    return 100 * sum(n for _, n in conta.most_common(2)) / len(recensioni)


def margine(recensioni, prove=1000):
    """Intervallo al 95%, estraendo a caso le persone: una sola può scrivere molte recensioni."""
    persone = defaultdict(lambda: [0, 0])
    for i, r in enumerate(recensioni):
        persona = persone[r.utente or i]
        persona[0] += r.trieste
        persona[1] += 1
    valori = np.array(list(persone.values()))
    caso = np.random.default_rng(1)
    somme = [valori[caso.integers(0, len(valori), len(valori))].sum(axis=0) for _ in range(prove)]
    return [tondo(x) for x in np.percentile([100 * t / n for t, n in somme], [2.5, 97.5])]


def linea_del_tempo(recensioni):
    """Un tratto per anno; il 2020 è diviso prima e dopo l'inizio della pandemia. [nome, mesi, recensioni, quota]"""
    tratti = [(str(a), a, 1, 12) for a in range(dati.PRIMO_ANNO, 2020)]
    tratti += [("gen-feb 2020", 2020, 1, 2), ("mar-dic 2020", 2020, 3, 12), ("2021", 2021, 1, 12),
               ("2022", 2022, 1, 12), ("gen-giu 2023", 2023, 1, dati.ULTIMO_MESE)]
    righe = []
    for nome, anno, da, a in tratti:
        scelte = [r for r in recensioni if r.anno == anno and da <= r.mese <= a]
        righe.append([nome, a - da + 1, len(scelte), tondo(quota(scelte))])
    return righe


def analizza(database, cartella_config):
    attrazioni, recensioni = dati.leggi(database, *dati.leggi_config(cartella_config))
    nomi = dati.leggi_nomi(cartella_config)
    prima, dopo = ([r for r in recensioni if r.anno in anni] for anni in (PRIMA, DOPO))
    a, b = (Counter(r.attrazione for r in lato) for lato in (prima, dopo))

    def punti(id_):
        return 100 * (a[id_] / len(prima) - b[id_] / len(dopo))

    def per_provincia(da, al):
        conta = [Counter(attrazioni[r.attrazione].provincia for r in lato) for lato in (da, al)]
        return {p: tondo(calo(conta[0][p], conta[1][p])) for p in dati.PROVINCE}

    di_trieste = sorted((i for i in a | b if attrazioni[i].provincia == "Trieste"), key=punti, reverse=True)
    primi = di_trieste[:4]
    noti = Counter(r.attrazione for r in recensioni if r.trieste and r.anno <= 2019)
    simboli = {i for i, _ in noti.most_common(2)}
    estate = {anno: [r for r in recensioni if r.anno == anno and r.mese in ESTATE] for anno in (2019, 2022)}
    righe, attesa = per_notorieta(recensioni, prima, dopo)
    tipi = {}
    for tipo in dati.TIPI:
        conta = [Counter(r.trieste for r in lato if attrazioni[r.attrazione].tipo == tipo) for lato in (prima, dopo)]
        tipi[tipo] = [tondo(calo(conta[0][lato], conta[1][lato])) for lato in (False, True)]
    ultimo = dati.ULTIMO_ANNO
    return {
        "recensioni": len(recensioni),
        "luoghi": len({r.attrazione for r in recensioni}),
        "tempo": linea_del_tempo(recensioni),
        "primo_semestre_2017_2019": tondo(quota([r for r in prima if r.mese <= dati.ULTIMO_MESE])),
        "prima": tondo(quota(prima)),
        "dopo": tondo(quota(dopo)),
        "margini": {"prima": margine(prima), "dopo": margine(dopo),
                    str(ultimo): margine([r for r in recensioni if r.anno == ultimo])},
        # Calo in ogni provincia, prima della pandemia e tra i due periodi.
        "province_2016_2019": per_provincia([r for r in recensioni if r.anno == 2016],
                                            [r for r in recensioni if r.anno == 2019]),
        "province": per_provincia(prima, dopo),
        "primi_due": {p: tondo(primi_due([r for r in prima if attrazioni[r.attrazione].provincia == p]))
                      for p in dati.PROVINCE},
        "estate": {"Trieste": tondo(calo(*(sum(r.trieste for r in e) for e in estate.values()))),
                   "Resto": tondo(calo(*(sum(not r.trieste for r in e) for e in estate.values())))},
        "spiegazioni": {
            "La lingua": tondo(spiega(prima, dopo, lambda r: r.lingua)),
            "Il mese della visita": tondo(spiega(prima, dopo, lambda r: r.mese)),
            "La provenienza": tondo(spiega(prima, dopo, provenienza)),
            "Con chi si viaggia": tondo(spiega(prima, dopo, lambda r: r.viaggio)),
            "Il tipo di luogo": tondo(spiega(prima, dopo, lambda r: attrazioni[r.attrazione].tipo)),
        },
        "punti_persi": [[nomi.get(i, "Luogo inventato"), tondo(punti(i))] for i in primi]
        + [["Tutti gli altri luoghi", tondo(sum(map(punti, di_trieste[4:])))]],
        "cali": {nome: tondo(calo(a[i], b[i])) for i, nome in nomi.items() if a[i]},
        "notorieta": righe,
        "attesa": tondo(attesa),
        "senza_simboli": [tondo(quota([r for r in lato if r.attrazione not in simboli])) for lato in (prima, dopo)],
        "stessi_luoghi": [tondo(quota([r for r in lato if r.attrazione in a])) for lato in (prima, dopo)],
        "per_persona": [tondo(quota_per_persona(lato)) for lato in (prima, dopo)],
        "tipi": tipi,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True, help="database SQLite")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, default=RISULTATI)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"{args.db} non esiste")
    risultati = analizza(args.db, args.config)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(risultati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Creato {args.out}: {risultati['recensioni']} recensioni ridotte a "
          f"{args.out.stat().st_size / 1e3:.0f} KB di totali")


if __name__ == "__main__":
    main()
