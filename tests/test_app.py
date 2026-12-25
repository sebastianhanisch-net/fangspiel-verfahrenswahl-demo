"""AppTest: Standard, beide Schnellstarts, die Einstellung in beiden Stellungen, Permalink, PDF-Knopf, Tabellen und Wegweiser."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import fvw_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrics(at):
    return {m.label: (m.value, m.delta) for m in at.metric}


def test_app_loads_with_the_mean_view():
    at = _fresh_app()
    assert _metrics(at) == {"Ohne Ortung": ("6,86", ""), "Eine einzige Ortung": ("3,43", "-3,43 Runden"), "Ortung nach jedem Zug": ("3,31", "-3,55 Runden")}
    assert "Die erste Meldung holt fast alles" in at.success[0].value
    assert not at.get("error")


def test_example_view_shows_the_plan_and_whole_numbers():
    at = _fresh_app()
    at.sidebar.radio(key="ansicht_radio").set_value(C.ANSICHT_BEISPIEL).run()
    assert not at.exception
    assert _metrics(at) == {"Ohne Ortung": ("7", ""), "Eine einzige Ortung": ("4", "-3 Runden"), "Ortung nach jedem Zug": ("4", "-3 Runden")}
    assert any("Der Beispielplan" in m.value for m in at.markdown)
    assert len(at.get("plotly_chart")) == 3
    at.sidebar.radio(key="ansicht_radio").set_value(C.ANSICHT_MITTEL).run()
    assert len(at.get("plotly_chart")) == 2 and _metrics(at)["Ohne Ortung"][0] == "6,86"


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset(name):
    at = _fresh_app()
    at.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert at.session_state["ansicht_radio"] == C.PRESETS[name]["ansicht"]


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert len(labels) == 3
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_permalink_is_read_and_unknown_values_are_ignored():
    at = _fresh_app(ansicht=C.ANSICHT_BEISPIEL)
    assert at.session_state["ansicht_radio"] == C.ANSICHT_BEISPIEL and _metrics(at)["Ohne Ortung"][0] == "7"
    at = _fresh_app(ansicht="unsinn")
    assert at.session_state["ansicht_radio"] == C.ANSICHT_MITTEL


def test_pdf_is_built_only_on_click_and_dropped_when_the_view_changes():
    at = _fresh_app()
    assert not at.get("download_button")
    at.button(key="pdf_knopf").click().run()
    assert at.get("download_button") and at.session_state["pdf"][0][:5] == b"%PDF-"
    at.sidebar.radio(key="ansicht_radio").set_value(C.ANSICHT_BEISPIEL).run()
    assert not at.get("download_button")
    at.button(key="pdf_knopf").click().run()
    assert at.get("download_button") and at.session_state["pdf"][0][:5] == b"%PDF-"


@pytest.mark.parametrize("ansicht", list(C.ANSICHT_NAMEN))
def test_tables_and_signpost(ansicht):
    at = _fresh_app(ansicht=ansicht)
    a, b, wegweiser = (t.value for t in at.table)
    assert list(a["Was die Jäger erfahren"]) == ["nichts", "Standort alle 4 Züge", "Standort alle 2 Züge",
                                                 "Standort einmal (am besten gleich nach dem ersten Zug)", "Standort nach jedem Zug", "ständige Sicht (Start bekannt)"]
    assert len(b) == 4 and len(wegweiser) == 8 and list(wegweiser.columns) == ["Lage", "Was man nimmt", "Befund", "Voraussetzung", "Demo"]
    assert any("Nicht gemessen, darum ohne Rat" in m.value for m in at.markdown)


def test_no_text_uses_banned_words():
    at = _fresh_app()
    text = " ".join(str(e.value) for art in (at.markdown, at.caption, at.success) for e in art) + " ".join(t.value.to_string() for t in at.table)
    for wort in ("Stück", "Preset", "Phase 0", "Manhunt", "Scotland", "Kante", "trägt"):
        assert wort not in text, wort
