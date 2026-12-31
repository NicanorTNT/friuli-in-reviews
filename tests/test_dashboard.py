import json
import re

import genera_dati
import pytest

from friuli import controlli, dati, rete, testi
from friuli.dashboard import AVVISO_ESEMPIO, RADICE, crea, riempi


@pytest.fixture(scope="module")
def raccolta(tmp_path_factory):
    cartella = tmp_path_factory.mktemp("esempio")
    genera_dati.genera(cartella)
    return cartella


@pytest.fixture(scope="module")
def letti(raccolta):
    return dati.leggi(raccolta, *dati.leggi_config(RADICE / "config"))


@pytest.fixture(scope="module")
def pagina(raccolta):
    return crea(raccolta, RADICE / "config", esempio=True)


@pytest.fixture(scope="module")
def contenuto(pagina):
    return json.loads(re.search(r'type="application/json">(.*?)</script>', pagina, re.DOTALL).group(1))


def test_attrazioni_lette_con_provincia_e_tipo(letti):
    attrazioni = {a.nome: a for a in letti[0].values()}
    for provincia, voci in genera_dati.ATTRAZIONI.items():
        assert all(attrazioni[nome].provincia == provincia for nome, _ in voci)
    assert attrazioni["Basilica Inventata"].tipo == "Luoghi di culto"
    assert attrazioni["Piazza Esempio"].recensioni_dichiarate == 1000


def test_copie_note(letti):
    assert len(letti[1]) - len(dati.togli_ripetute(letti[1])) == genera_dati.RIPETUTE


def test_attrazione_fuori_dagli_elenchi_segnalata(raccolta, tmp_path):
    elenco = (raccolta / "ThingsToDo" / "Attractions.csv").read_text(encoding="utf-8").splitlines()
    (tmp_path / "ThingsToDo").mkdir()
    (tmp_path / "ThingsToDo" / "Attractions.csv").write_text("\n".join(elenco[:2]) + "\n", encoding="utf-8")
    (tmp_path / "ReviewsThingsToDo").mkdir()
    for origine in (raccolta / "ReviewsThingsToDo").glob("*/*-Italian.csv"):
        copia = tmp_path / "ReviewsThingsToDo" / origine.parent.name / origine.name
        copia.parent.mkdir(exist_ok=True)
        copia.write_bytes(origine.read_bytes())
    with pytest.warns(UserWarning, match="non sono in nessun elenco"):
        attrazioni, recensioni = dati.leggi(tmp_path, {}, {})
    assert {r.attrazione for r in recensioni} == set(attrazioni) == {1}


def test_nessun_dato_personale(pagina):
    for vietato in ("utente_", "Città Inventata", "Testo inventato", "Titolo inventato", "Recensione ripetuta"):
        assert vietato not in pagina


def test_ogni_riga_ha_solo_i_campi_previsti(contenuto):
    assert all(len(riga) == 6 and all(isinstance(v, int) for v in riga) for riga in contenuto["R"])


def test_compaiono_solo_le_attrazioni_recensite(contenuto):
    nomi = {a[0] for a in contenuto["A"]}
    assert genera_dati.VUOTA[0] not in nomi
    assert len(nomi) == sum(map(len, genera_dati.ATTRAZIONI.values()))


def test_pagina_completa_e_senza_risorse_esterne(pagina):
    assert not re.search(r"__[A-Z]+__", pagina)
    assert not re.search(r'(?:src|href)="https?:', pagina)


def da(utente, attrazione, anno=2019):
    return dati.Recensione(attrazione, utente, "", anno, 5, 5, None, "Italian")


def test_rete_conta_le_persone_in_comune():
    periodo = rete.rete_periodo([da("a", 10), da("a", 11), da("b", 10), da("b", 11), da("c", 10), da(None, 11)],
                                2019, 2019)
    assert periodo["archi"] == {(10, 11): 2}
    assert (periodo["persone"], periodo["persone_con_piu"]) == (3, 2)


def luogo(id_, provincia):
    return dati.Attrazione(id_, str(id_), "", "Altro", provincia, None, None)


def test_province_visitate_e_legami_interni():
    attrazioni = {1: luogo(1, "Trieste"), 2: luogo(2, "Trieste"), 3: luogo(3, "Udine"), 4: luogo(4, "Gorizia"),
                  5: luogo(5, "Non indicata")}
    visite = {"a": {1, 2}, "b": {1, 3}, "c": {1, 3, 4}, "d": {1}, "e": {1, 5}}
    assert rete.province_visitate(visite, attrazioni) == [2, 1, 1]
    assert rete.legami_interni({"a": {1, 2}, "b": {1, 3}}, attrazioni)[0] == 50
    assert rete.legami_interni({"a": {1}}, attrazioni) == (0, 0)


def test_la_mappa_rispetta_il_limite_di_nodi(letti, monkeypatch):
    attrazioni, recensioni = letti
    monkeypatch.setattr(rete, "MASSIMO_NODI", 8)
    mappa, periodi = rete.analizza(recensioni, attrazioni, list(attrazioni))
    assert len(mappa["n"]) == 8
    assert all(a < 8 and b < 8 for a, b, _ in mappa["e"])
    assert len(periodi[0]["visitatori"]) > 8


def test_i_legami_inventati_restano_nella_provincia(letti):
    attrazioni, recensioni = letti
    visite = rete.visite_per_persona(recensioni, 2012, 2022)
    osservata, attesa, massimo = controlli.province_contro_caso(visite, attrazioni, prove=3)
    assert osservata > massimo + 10
    assert abs(massimo - attesa) < 8


def test_riempi_non_tocca_i_testi_inseriti():
    assert riempi("__A__ __B__", {"__A__": "scrivo __B__", "__B__": "fine"}) == "scrivo __B__ fine"
    with pytest.raises(ValueError, match="__B__"):
        riempi("__A__ __B__", {"__A__": ""})


def test_una_conclusione_smentita_ferma_il_programma():
    with pytest.raises(ValueError, match="Trieste scende"):
        testi.verifica(False, "Trieste scende")


def test_la_pagina_pubblicata_usa_i_dati_inventati(pagina):
    pubblicata = (RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert AVVISO_ESEMPIO in pubblicata
    assert pubblicata == pagina, "rigenera la pagina con: python -m friuli.dashboard --esempio"
