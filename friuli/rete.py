"""Rete delle attrazioni recensite dalle stesse persone.

Nodo = attrazione. Collegamento = visitatori che hanno recensito entrambe nello stesso periodo.
"""
from collections import Counter, defaultdict
from itertools import combinations

import networkx as nx
import numpy as np

from .dati import PRIMO_ANNO, PROVINCE, ULTIMO_ANNO

PERIODI = [(PRIMO_ANNO, ULTIMO_ANNO), (2017, 2019), (2020, 2021), (2022, 2022)]
PERIODI += [(anno, anno) for anno in range(PRIMO_ANNO, ULTIMO_ANNO + 1)]

# Oltre questo numero di cerchi la mappa non si legge più. I conteggi usano comunque tutte le attrazioni.
MASSIMO_NODI = 150
PERSONE_MINIME = 2


def etichetta(inizio, fine):
    return str(inizio) if inizio == fine else f"{inizio}-{fine}"


def visite_per_persona(recensioni, inizio, fine):
    visite = defaultdict(set)
    for r in recensioni:
        if r.utente and r.anno is not None and inizio <= r.anno <= fine:
            visite[r.utente].add(r.attrazione)
    return visite


def rete_periodo(recensioni, inizio, fine):
    """Conta visitatori e collegamenti di un periodo e ordina le attrazioni per PageRank."""
    visite = visite_per_persona(recensioni, inizio, fine)
    archi, visitatori, con_altre = Counter(), Counter(), Counter()
    for viste in visite.values():
        visitatori.update(viste)
        if len(viste) > 1:
            con_altre.update(viste)
            archi.update(combinations(sorted(viste), 2))
    grafo = nx.Graph()
    grafo.add_weighted_edges_from((a, b, n) for (a, b), n in archi.items())
    pagerank = nx.pagerank(grafo, weight="weight") if grafo else {}
    ordine = sorted(pagerank, key=lambda x: (-pagerank[x], x))
    return {
        "etichetta": etichetta(inizio, fine),
        "visite": visite,
        "persone": len(visite),
        "persone_con_piu": sum(len(v) > 1 for v in visite.values()),
        "archi": archi,
        "visitatori": visitatori,
        "con_altre": con_altre,
        "posizione": {x: i + 1 for i, x in enumerate(ordine)},
        "grafo": grafo,
    }


def disponi(grafo, visitatori):
    """Calcola posizioni fisse, valide per tutti i periodi, così i cambiamenti si vedono."""
    forza = dict(grafo.degree(weight="weight"))
    # Legami ripetuti, pesati sulla popolarità: altrimenti i luoghi più famosi attirano tutto al centro.
    principale = nx.Graph()
    for a, b, d in grafo.edges(data=True):
        if d["weight"] > 1:
            principale.add_edge(a, b, weight=(d["weight"] - 1) / (forza[a] * forza[b]) ** 0.5 * 8)
    if not principale:
        raise ValueError("nessuna coppia di attrazioni ha almeno due visitatori in comune: dati insufficienti")
    nucleo = max(nx.connected_components(principale), key=len)
    pos = nx.spring_layout(principale.subgraph(nucleo), weight="weight", k=0.42, iterations=600, seed=7)

    resto = [n for n in grafo if n not in pos]
    if resto:
        iniziali = dict(pos)
        for n in resto:
            vicini = [pos[m] for m in grafo[n] if m in pos] or [[0, 0]]
            iniziali[n] = np.mean(vicini, axis=0) * 1.15 + np.random.RandomState(n).normal(0, 0.05, 2)
        pos = nx.spring_layout(grafo, pos=iniziali, fixed=list(pos), k=0.3, iterations=60, seed=7, weight=None)

    nodi = sorted(grafo, key=lambda x: (-forza[x], x))
    xy = np.array([pos[n] for n in nodi])
    xy -= np.median(xy, axis=0)
    return nodi, _distanzia(xy, np.array([visitatori[n] for n in nodi]))


def _distanzia(xy, visitatori):
    """Distribuisce i nodi nello spazio e separa quelli che si sovrappongono."""
    raggio = 0.03 + 0.115 * (visitatori / visitatori.max()) ** 0.5
    angolo = np.arctan2(xy[:, 1], xy[:, 0])
    ordine = np.argsort(np.linalg.norm(xy, axis=1))
    area = (raggio + 0.03) ** 2
    cumulata = np.empty(len(xy))
    cumulata[ordine] = np.cumsum(area[ordine]) - area[ordine] / 2
    distanza = (cumulata / area.sum()) ** 0.5
    xy = np.c_[np.cos(angolo) * distanza * 1.45, np.sin(angolo) * distanza]
    for _ in range(1500):
        delta = xy[:, None] - xy[None]
        separazione = np.linalg.norm(delta, axis=2) + 1e-9
        sovrapposizione = np.clip((raggio[:, None] + raggio[None]) * 0.95 - separazione, 0, None)
        np.fill_diagonal(sovrapposizione, 0)
        if sovrapposizione.max() < 2e-3:
            break
        xy += (delta / separazione[..., None] * sovrapposizione[..., None]).sum(1) * 0.2
    return (xy - xy.min(0)) / (xy.max(0) - xy.min(0))


def province_visitate(visite, attrazioni):
    """Persone con più attrazioni: [in una sola provincia, in due, in tre o quattro]."""
    conteggi = [0, 0, 0]
    for viste in visite.values():
        if len(viste) > 1:
            province = {attrazioni[a].provincia for a in viste} - {"Non indicata"}
            if province:
                conteggi[min(len(province), 3) - 1] += 1
    return conteggi


def legami_interni(visite, attrazioni):
    """Quanti legami restano nella stessa provincia: (quota osservata, quota attesa per caso), in %.

    Ogni persona pesa in modo simile, qualunque sia il numero di luoghi recensiti. La quota attesa
    è quella che si avrebbe se i luoghi si combinassero solo in base alla loro popolarità.
    """
    interni = totale = 0
    peso = Counter()
    for viste in visite.values():
        province = Counter(attrazioni[a].provincia for a in viste)
        n = len(viste)
        if n < 2:
            continue
        interni += sum(k * (k - 1) / 2 for k in province.values()) / (n - 1)
        totale += n / 2
        peso.update(province)
    if not totale:
        return 0, 0
    somma = peso.total()
    return 100 * interni / totale, 100 * sum((p / somma) ** 2 for p in peso.values())


def analizza(recensioni, attrazioni, ordine):
    """Prepara ciò che serve alla mappa. `ordine` elenca gli id nell'ordine usato dalla pagina.

    Le chiavi sono brevi perché finiscono nella pagina: n = riga dell'attrazione, p = posizione,
    f = periodi, v = visitatori, m = visitatori con altre attrazioni, r = posizione per PageRank,
    e = collegamenti, g = provincia, gu = persone per numero di province.
    """
    recensioni = [r for r in recensioni if r.nel_periodo]
    periodi = [rete_periodo(recensioni, a, b) for a, b in PERIODI]
    totale = periodi[0]
    grafo = totale["grafo"]
    scelti = sorted(grafo, key=lambda x: (-totale["visitatori"][x], x))[:MASSIMO_NODI]
    ridotto = grafo.subgraph(scelti)
    nodi, posizioni = disponi(ridotto.subgraph([n for n in ridotto if ridotto.degree(n)]), totale["visitatori"])

    indice = {n: i for i, n in enumerate(nodi)}
    riga = {id_: i for i, id_ in enumerate(ordine)}
    archi = sorted((e for e, n in totale["archi"].items()
                    if n >= PERSONE_MINIME and e[0] in indice and e[1] in indice),
                   key=lambda e: (-totale["archi"][e], e))
    mappa = {
        "n": [riga[n] for n in nodi],
        "p": [[round(float(v), 4) for v in xy] for xy in posizioni],
        "f": [[p["etichetta"], p["persone"], p["persone_con_piu"]] for p in periodi],
        "v": [[p["visitatori"][n] for p in periodi] for n in nodi],
        "m": [[p["con_altre"][n] for p in periodi] for n in nodi],
        "r": [[p["posizione"].get(n, 0) for p in periodi] for n in nodi],
        "e": [[indice[a], indice[b], [p["archi"][a, b] for p in periodi]] for a, b in archi],
        "g": [PROVINCE.index(attrazioni[n].provincia) for n in nodi],
        "gu": [province_visitate(p["visite"], attrazioni) for p in periodi[:4]],
    }
    return mappa, periodi
