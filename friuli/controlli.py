"""Controllo citato nel README: chi visita più luoghi resta davvero nella stessa provincia?

Confronta la quota di legami interni alle province con quella ottenuta abbinando le visite a caso.

Uso:
    python -m friuli.controlli --dati CARTELLA
"""
import argparse
import random
from pathlib import Path

from . import dati, rete

RADICE = Path(__file__).resolve().parent.parent


def mescola(visite, casuale, scambi=100_000):
    """Scambia luoghi tra persone: restano uguali le visite di ognuno e la popolarità dei luoghi."""
    visite = [set(v) for v in visite]
    for _ in range(scambi):
        prima, seconda = casuale.sample(visite, 2)
        a, b = casuale.choice(sorted(prima)), casuale.choice(sorted(seconda))
        if b not in prima and a not in seconda:
            prima.symmetric_difference_update((a, b))
            seconda.symmetric_difference_update((a, b))
    return dict(enumerate(visite))


def province_contro_caso(visite, attrazioni, prove=20):
    """Quota di legami interni osservata, attesa e massima tra le prove casuali, in %."""
    osservata, attesa = rete.legami_interni(visite, attrazioni)
    piu_luoghi = [v for v in visite.values() if len(v) > 1]
    casuale = random.Random(1)
    return osservata, attesa, max(
        rete.legami_interni(mescola(piu_luoghi, casuale), attrazioni)[0] for _ in range(prove))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dati", type=Path, default=RADICE / "dati")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    args = parser.parse_args()
    if not (args.dati / "ThingsToDo").is_dir():
        parser.error(f"in {args.dati} manca la cartella ThingsToDo")
    attrazioni, recensioni = dati.leggi(args.dati, *dati.leggi_config(args.config))
    recensioni = dati.togli_ripetute(recensioni)
    for inizio, fine in rete.PERIODI[:4]:
        visite = rete.visite_per_persona(recensioni, inizio, fine)
        osservata, attesa, massimo = province_contro_caso(visite, attrazioni)
        print(f"{rete.etichetta(inizio, fine)}: legami nella stessa provincia {osservata:.1f}% "
              f"(attesi {attesa:.1f}%, massimo in 20 abbinamenti casuali {massimo:.1f}%)")


if __name__ == "__main__":
    main()
