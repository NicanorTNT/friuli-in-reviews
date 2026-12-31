"""Crea la dashboard in un unico file HTML, senza testi delle recensioni né dati degli utenti.

Uso:
    python -m friuli.dashboard --esempio          dati inventati, in docs/index.html
    python -m friuli.dashboard --dati CARTELLA    dati reali, in dati/dashboard.html (esclusa da Git)

La pagina contiene una riga per recensione: quella con i dati reali non va pubblicata.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

from . import dati, rete, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
VIAGGI = {"Couples": 1, "Family": 2, "Friends": 3, "Solo": 4, "Business": 5}
LINGUE = {"Italian": 0, "English": 1, "German": 2, "Russian": 3}
ALTRA_LINGUA = 4
AVVISO_ESEMPIO = ('<p class="k"><strong>Dati inventati.</strong> Attrazioni, utenti e recensioni di questa pagina '
                  "non esistono: mostrano come funziona la dashboard. I risultati reali sono nel README.</p>")
SENZA_OSSERVAZIONI = "Con i dati reali qui compaiono le osservazioni sulla rete."


def righe_pubbliche(recensioni, ordine):
    """Solo i campi necessari ai grafici, ordinati in modo da non rivelare l'ordine di raccolta."""
    indice = {id_: i for i, id_ in enumerate(ordine)}
    return sorted(
        [indice[r.attrazione], r.anno or 0, r.mese or 0, r.voto, VIAGGI.get(r.viaggio, 0),
         LINGUE.get(r.lingua, ALTRA_LINGUA)]
        for r in recensioni)


def crea(cartella_dati, cartella_config, esempio=False):
    """Restituisce l'HTML completo della dashboard."""
    tipi, correzioni = dati.leggi_config(cartella_config)
    attrazioni, lette = dati.leggi(cartella_dati, tipi, correzioni)
    recensioni = dati.togli_ripetute(lette)
    raccolte = Counter(r.attrazione for r in lette)
    ordine = [id_ for id_ in attrazioni if raccolte[id_]]
    mappa, periodi = rete.analizza(recensioni, attrazioni, ordine)

    contenuto = {
        "T": dati.TIPI,
        "P": dati.PROVINCE,
        "A": [[a.nome, dati.TIPI.index(a.tipo), a.categoria, a.voto, a.recensioni_dichiarate, raccolte[a.id],
               dati.PROVINCE.index(a.provincia)] for a in map(attrazioni.get, ordine)],
        "R": righe_pubbliche(recensioni, ordine),
        "G": mappa,
    }
    sommario = testi.Riepilogo(recensioni, attrazioni, periodi)
    risultati = testi.risultati_generici(sommario) if esempio else testi.risultati_friuli(sommario)
    voci_rete = [SENZA_OSSERVAZIONI] if esempio else testi.rete_friuli(sommario)
    corrette = sum(id_ in correzioni for id_ in ordine)

    web = RADICE / "web"
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__AVVISO__": AVVISO_ESEMPIO if esempio else "",
        "__RIS__": testi.elenco_risultati(risultati),
        "__RETE__": testi.elenco(voci_rete) + f'<p class="m">{testi.NOTA_RETE}</p>',
        "__COR__": f"Per {corrette} attrazioni il tipo è stato corretto a mano." if corrette else "",
        "__NOD__": f"Ogni cerchio è un'attrazione: sono le {len(mappa['n'])} con più visitatori, su "
                   f"{testi.intero(len(ordine))}.",
        "__ATT__": f"Altre {testi.intero(len(attrazioni) - len(ordine))} attrazioni sono negli elenchi di "
                   "TripAdvisor ma senza recensioni raccolte: qui non compaiono.",
        "__LIM__": testi.elenco(testi.limiti(sommario, len(lette))),
        "__JS__": (web / "app.js").read_text(encoding="utf-8"),
        # "<" va protetto, altrimenti un nome con "</script>" chiuderebbe il blocco dati.
        "__DATA__": json.dumps(contenuto, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
    }
    return riempi((web / "template.html").read_text(encoding="utf-8"), parti)


def riempi(modello, parti):
    """Sostituisce i segnaposto in un solo passaggio, senza toccare i testi appena inseriti."""
    presenti = set(re.findall(r"__[A-Z]+__", modello))
    if presenti != parti.keys():
        raise ValueError(f"segnaposto non corrispondenti: {sorted(presenti ^ parti.keys())}")
    return re.sub(r"__[A-Z]+__", lambda m: parti[m.group()], modello)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dati", type=Path, default=RADICE / "dati", help="cartella con i CSV raccolti")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, help="file da creare")
    parser.add_argument("--esempio", action="store_true", help="usa i dati inventati di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        args.dati = ESEMPIO
    if args.out is None:
        args.out = RADICE / ("docs/index.html" if args.esempio else "dati/dashboard.html")
    if not (args.dati / "ThingsToDo").is_dir():
        parser.error(f"in {args.dati} manca la cartella ThingsToDo")
    pagina = crea(args.dati, args.config, args.esempio)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(pagina, encoding="utf-8", newline="\n")
    print(f"Creata {args.out} ({args.out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
