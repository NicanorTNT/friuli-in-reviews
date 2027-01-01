import copy
import json
import re

import genera_dati
import pytest

from friuli import analisi, articolo, dati, testi

CONFIG = articolo.RADICE / "config"


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    percorso = tmp_path_factory.mktemp("esempio") / "recensioni.db"
    genera_dati.genera(percorso)
    return percorso


@pytest.fixture(scope="module")
def letti(database):
    return dati.leggi(database, *dati.leggi_config(CONFIG))


@pytest.fixture(scope="module")
def reali():
    return json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))


def recensioni(trieste=0, altrove=0, **campi):
    base = {"anno": 2019, "mese": 5, "utente": None, "lingua": "Italian", "viaggio": None, "provenienza": None}
    return [dati.Recensione(attrazione=1 if ts else 2, trieste=ts, **base | campi)
            for ts, n in ((True, trieste), (False, altrove)) for _ in range(n)]


def test_lettura(letti):
    attrazioni, lette = letti
    assert len(attrazioni) == sum(map(len, genera_dati.ATTRAZIONI.values()))  # senza il luogo senza provincia
    assert not {r.utente for r in lette} & {"utente_inventato_copia", "utente_inventato_fuori",
                                            "utente_inventato_altrove"}
    assert max((r.anno, r.mese) for r in lette) == (dati.ULTIMO_ANNO, dati.ULTIMO_MESE)
    assert all(r.trieste == (attrazioni[r.attrazione].provincia == "Trieste") for r in lette)


def test_il_database_non_viene_modificato(database):
    prima = database.read_bytes()
    dati.leggi(database, *dati.leggi_config(CONFIG))
    assert database.read_bytes() == prima
    assert [f.name for f in database.parent.iterdir()] == [database.name]


def test_vince_il_tipo_piu_specifico():
    tipi = {"Religious Sites": "Patrimonio storico", "Churches & Cathedrals": "Luoghi di culto"}
    assert dati.tipo_di_visita("Religious Sites • Churches & Cathedrals", tipi) == "Luoghi di culto"
    assert dati.tipo_di_visita("Mai vista", tipi) == dati.tipo_di_visita(None, tipi) == "Altro"


def test_spiega_solo_la_composizione():
    italiani, stranieri = recensioni(40, 60), recensioni(80, 20, lingua="English")
    # Gli stranieri spariscono, ma ognuno sceglie come prima: la lingua spiega tutto il calo, da 60 a 40.
    assert analisi.spiega(italiani + stranieri, italiani, lambda r: r.lingua) == pytest.approx(20)
    # Cambiano le scelte e non la composizione: la lingua non spiega niente.
    assert analisi.spiega(italiani, recensioni(20, 80), lambda r: r.lingua) == pytest.approx(0)


def test_quota_attesa_con_il_calo_degli_altri():
    storia = recensioni(200, 200, anno=2015)
    prima, dopo = recensioni(100, 100), recensioni(10, 50, anno=2021)
    righe, attesa = analisi.per_notorieta(storia + prima + dopo, prima, dopo)
    assert righe == [[None, None], [None, None], [-50, -90], [None, None]]
    assert attesa == pytest.approx(50)  # con lo stesso calo Trieste sarebbe rimasta a metà


def test_quota_per_persona():
    uno, altri = recensioni(9, 0, utente="a"), recensioni(0, 1, utente="b")
    assert analisi.quota(uno + altri) == 90
    assert analisi.quota_per_persona(uno + altri) == 50


def test_risultati(reali):
    assert min(n for _, _, n, _ in reali["tempo"]) > 500
    assert sum(mesi for _, mesi, _, _ in reali["tempo"]) == 12 * 11 + dati.ULTIMO_MESE
    assert sum(n for _, _, n, _ in reali["tempo"]) == reali["recensioni"]
    assert sum(p for _, p in reali["punti_persi"]) == pytest.approx(reali["prima"] - reali["dopo"], abs=0.15)
    assert {nome for nome, _ in reali["punti_persi"][:-1]} < set(dati.leggi_nomi(CONFIG).values())


def test_pagina_pubblicata_aggiornata(reali):
    pagina = (articolo.RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert pagina == articolo.crea(reali), "rigenera la pagina con: python -m friuli.articolo"
    assert not re.search(r'<script|<link(?! rel="icon" type="image/svg\+xml" href="data:)|src=|@import|url\(', pagina)


def test_esempio(database):
    risultati = analisi.analizza(database, CONFIG)
    pagina = articolo.crea(risultati, esempio=True)
    assert "Dati inventati" in pagina and not re.search(r"__[A-Z]+__", pagina)
    for vietato in ("utente_", "Città Inventata", "Piazza Esempio"):
        assert vietato not in pagina + json.dumps(risultati, ensure_ascii=False)


@pytest.mark.parametrize(("chiave", "valore", "messaggio"), [
    ("primi_due", {"Trieste": 20, "Udine": 18}, "simboli"),
    ("attesa", 33, "notorietà"),
    ("estate", {"Trieste": -60, "Resto": -63}, "estate"),
])
def test_una_conclusione_falsa_ferma_la_pagina(reali, chiave, valore, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        testi.frasi(copy.deepcopy(reali) | {chiave: valore})


def test_riempi_non_tocca_i_testi_inseriti():
    assert articolo.riempi("__A__ __B__", {"__A__": "scrivo __B__", "__B__": "fine"}) == "scrivo __B__ fine"
    with pytest.raises(ValueError, match="__B__"):
        articolo.riempi("__A__ __B__", {"__A__": ""})
