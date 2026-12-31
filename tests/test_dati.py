from dataclasses import replace

import pytest

from friuli.dashboard import RADICE
from friuli.dati import (
    TIPI,
    Recensione,
    codici,
    intero,
    leggi_config,
    provincia_dal_link,
    pulisci,
    tipo_di_visita,
    togli_ripetute,
    visita,
)

BASE = Recensione(10, "utente", "Un testo inventato.", 2019, 7, 5, "Couples", "Italian")


@pytest.mark.parametrize("valore, atteso", [
    ("Aug 2011 • Couples", (2011, 8, "Couples")), ("Aug 2011", (2011, 8, None)),
    ("Family", (None, None, "Family")), ("NONE", (None, None, None)), ("", (None, None, None)),
])
def test_visita(valore, atteso):
    assert visita(valore) == atteso


def test_numeri_e_campi_vuoti():
    assert intero("8,739") == 8739
    assert intero("NONE") is None
    assert pulisci(" None ") is None


def test_codici():
    assert codici("/Attraction_Review-g187813-d602729-Reviews-Nome.html") == (187813, 602729)
    assert codici("/pagina-senza-codici.html") is None


@pytest.mark.parametrize("link, atteso", [
    ("x-Udine_Province_of_Udine_Friuli.html", "Udine"), ("x-Trieste_Province_of_Tri.html", "Trieste"),
    ("x_Province_of_.html", None), ("Urbino_Province_of_Pesaro_and_Urbino.html", None), ("x.html", None),
])
def test_provincia_anche_se_il_link_e_troncato(link, atteso):
    assert provincia_dal_link(link) == atteso


def test_vince_il_tipo_piu_specifico():
    tipi = {"Castles": "Patrimonio storico", "Speciality Museums": "Musei"}
    assert tipo_di_visita("Castles • Speciality Museums", tipi) == "Musei"
    assert tipo_di_visita("Mai vista", tipi) == "Altro"
    assert tipo_di_visita("", tipi) == "Altro"


def test_configurazione_reale_valida():
    tipi, correzioni = leggi_config(RADICE / "config")
    assert set(tipi.values()) | set(correzioni.values()) <= set(TIPI)
    assert len(tipi) > 100


def test_tipo_sconosciuto_rifiutato(tmp_path):
    (tmp_path / "tipi_visita.csv").write_text("categoria_tripadvisor,tipo\nCastles,Castelli\n", encoding="utf-8")
    (tmp_path / "correzioni.csv").write_text("codice,nome,tipo\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Castelli"):
        leggi_config(tmp_path)


def test_togli_ripetute():
    altra_lingua, altra_attrazione = replace(BASE, lingua="English"), replace(BASE, attrazione=11)
    assert togli_ripetute([BASE, altra_lingua, altra_attrazione]) == [BASE, altra_attrazione]
