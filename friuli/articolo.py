"""Impagina l'articolo in un unico file HTML, senza JavaScript, a partire dai totali.

Uso:
    python -m friuli.articolo               risultati reali, in docs/index.html
    python -m friuli.articolo --esempio     dati inventati, in esempio/dati/index.html (esclusa da Git)
"""
import argparse
import json
import re
from html import escape
from pathlib import Path

from . import analisi, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
AVVISO = '<p class="avviso"><strong>Dati inventati.</strong> Questa pagina serve solo a provare il codice.</p>'
TRATTINO = "\u2011"  # non va a capo
LIVELLI = ("Meno di 20", "Da 20 a 99", "Da 100 a 499", "500 o più")


def segno(x):
    """Un calo in percentuale, con il segno meno tipografico."""
    return "n.d." if x is None else f"{x:+.0f}%".replace("-", "−")


def fascia(risultati):
    """La quota di Trieste scende lungo la pagina: un'unità di altezza ogni due mesi."""
    righe = "".join(
        f'<li style="--q:{q or 0};--mesi:{mesi}"><span>{escape(nome).replace("-", TRATTINO)}</span>'
        f"<b>{q or 0:.0f}</b></li>"
        for nome, mesi, _, q in risultati["tempo"])
    return f'<ol class="fascia" aria-label="Recensioni su Trieste ogni 100 in regione">{righe}</ol>'


def estate(risultati):
    voci = (("Notti dei turisti a Trieste", testi.NOTTI, "su"),
            ("Recensioni sul resto della regione", risultati["estate"]["Resto"], ""),
            ("Recensioni su Trieste", risultati["estate"]["Trieste"], "ts"))
    righe = "".join(f'<li class="{classe}"><span>{nome}</span><i style="--v:{abs(v or 0)}"></i><b>{segno(v)}</b></li>'
                    for nome, v, classe in voci)
    return f'<ul class="estate">{righe}</ul>'


def sospetti(risultati):
    persi = risultati["prima"] - risultati["dopo"]
    righe = "".join(
        f'<li><span>{escape(nome)}</span><i style="--v:{max(0, min(1, v / persi)):.3f}"></i>'
        f'<b>{testi.virgola(v).replace("-", "−")}</b></li>'
        for nome, v in sorted(risultati["spiegazioni"].items(), key=lambda x: x[1]))
    return f'<ul class="sospetti">{righe}</ul>'


def punti(risultati):
    """Una pila di blocchi: l'altezza è il numero di punti persi."""
    righe = "".join(f'<li style="--v:{max(v, 0)}"><span>{escape(nome)}</span><b>{testi.virgola(v)}</b></li>'
                    for nome, v in risultati["punti_persi"])
    return f'<ol class="punti">{righe}</ol>'


def notorieta(risultati):
    righe = []
    for nome, (altrove, trieste) in zip(LIVELLI, risultati["notorieta"], strict=True):
        segni = "".join(f'<i class="{classe}" style="--v:{-v}"></i>'
                        for classe, v in (("altrove", altrove), ("ts", trieste)) if v is not None)
        righe.append(f'<tr><th scope="row">{nome}</th><td class="segni" aria-hidden="true"><div>{segni}</div></td>'
                     f"<td>{segno(altrove)}</td><td>{segno(trieste)}</td></tr>")
    return ('<table><thead><tr><th scope="col">Recensioni fino al 2016</th><td></td>'
            '<th scope="col"><i class="altrove"></i>Altrove</th><th scope="col"><i class="ts"></i>Trieste</th></tr>'
            f'</thead><tbody>{"".join(righe)}</tbody></table>')


def confronto(risultati):
    voci = (("2017-2019", risultati["prima"]), ("Se contasse solo la fama", risultati["attesa"]),
            ("2020-2022", risultati["dopo"]))
    return '<ul class="confronto">' + "".join(
        f'<li style="--q:{v}"><b>{testi.virgola(v)}</b><span>{nome}</span></li>' for nome, v in voci) + "</ul>"


def crea(risultati, esempio=False):
    web = RADICE / "web"
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__AVVISO__": AVVISO if esempio else "",
        "__FASCIA__": fascia(risultati),
        "__ESTATE__": estate(risultati),
        "__RIGHE__": sospetti(risultati),
        "__PUNTI__": punti(risultati),
        "__NOTORIETA__": notorieta(risultati),
        "__CONFRONTO__": confronto(risultati),
        "__PERSI__": testi.virgola(risultati["prima"] - risultati["dopo"]),
        "__RECENSIONI__": testi.intero(risultati["recensioni"]),
        "__LUOGHI__": testi.intero(risultati["luoghi"]),
        **(testi.frasi_esempio if esempio else testi.frasi)(risultati),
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
    parser.add_argument("--esempio", action="store_true", help="usa il database di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        database, uscita = ESEMPIO / "recensioni.db", ESEMPIO / "index.html"
        if not database.is_file():
            parser.error("prima va eseguito: python esempio/genera_dati.py")
        risultati = analisi.analizza(database, RADICE / "config")
    else:
        uscita = RADICE / "docs" / "index.html"
        risultati = json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(crea(risultati, args.esempio), encoding="utf-8", newline="\n")
    print(f"Creato {uscita} ({uscita.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
