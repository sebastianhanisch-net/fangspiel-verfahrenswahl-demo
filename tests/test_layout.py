"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, der aktive hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jede Einstellung aus SETTING_SPECS). Der Test unten stellt sicher, dass wirklich jede Einstellung der
Seitenleiste dort steht: sonst bliebe der Schnellstart trotz Änderung markiert."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import fvw_constants as C
import fvw_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _ansichten():
    return list(C.ANSICHT_NAMEN)


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jede_einstellung_der_seitenleiste_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert schluessel == set(P.SETTING_SPECS)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_ein_preset_setzt_jede_einstellung(name):
    at = _app()
    andere = next(a for a in _ansichten() if a != C.PRESETS[name]["ansicht"])
    at.sidebar.radio(key="ansicht_radio").set_value(andere).run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert at.sidebar.radio(key="ansicht_radio").value == C.PRESETS[name]["ansicht"]
    assert _typen(at)[name] == "primary"


def test_eine_aenderung_verschiebt_die_hervorhebung():
    at = _app()
    erster, zweiter = list(C.PRESETS)
    at.sidebar.radio(key="ansicht_radio").set_value(C.ANSICHT_BEISPIEL).run()
    assert _typen(at) == {erster: "secondary", zweiter: "primary"}
    at.sidebar.button(key=f"preset_{erster}").click().run()
    assert _typen(at) == {erster: "primary", zweiter: "secondary"}
