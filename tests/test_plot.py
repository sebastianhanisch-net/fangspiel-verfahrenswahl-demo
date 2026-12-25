"""Balkendiagramm, Stadtplan-Bild und PDF-Zeichnung: Formen, Beschriftungen, feste Achsen."""

import fvw_constants as C
import fvw_evaluation as ev
import fvw_netz as N
import fvw_pdf_export as P
import fvw_plot as V
from fvw_studie import netz_fuer

NETZ = netz_fuer(C.BEISPIEL_SEED)
POS = N.gitter_positionen(C.ZEILEN, C.SPALTEN)


def test_bars_have_labels_fixed_axes_and_a_pattern_for_the_highlight():
    stufen = ev.stufen_a()
    fig = V.balken(ev.balken(stufen, C.ANSICHT_MITTEL), hervor=(stufen["einmal"].name,))
    spur = fig.data[0]
    assert list(spur.y) == [s.name for s in stufen.values()]
    assert list(spur.text) == ["6,86 (5 bis 9)", "5,66 (5 bis 7)", "4,42 (4 bis 5)", "3,43 (3 bis 5)", "3,31 (3 bis 4)", "2,31 (2 bis 3)"]
    assert list(spur.marker.pattern.shape) == ["", "", "", "/", "", ""]                 # Form, nicht nur Farbe
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange and fig.layout.dragmode is False
    assert list(fig.layout.xaxis.range) == [0, V.ACHSE_BIS] and fig.layout.yaxis.autorange == "reversed"
    assert max(spur.x) < V.ACHSE_BIS


def test_bars_of_the_example_plan_are_whole_rounds():
    reihen = ev.balken(ev.stufen_b(), C.ANSICHT_BEISPIEL)
    assert [(x, t) for _, x, t in reihen] == [(6.0, "6 Runden"), (4.0, "4 Runden"), (3.0, "3 Runden"), (2.0, "2 Runden")]


def test_map_of_the_example_plan():
    fig = V.stadtplan(NETZ, POS)
    station = next(t for t in fig.data if t.name == "Station")
    assert list(station.text) == [str(i) for i in range(12)]
    strecke = next(t for t in fig.data if t.name == "Strecke")
    assert len(strecke.x) == 3 * 13
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange and fig.layout.yaxis.scaleanchor == "x" and fig.layout.dragmode is False


def test_pdf_report_with_and_without_the_map():
    kopf, zeilen = ev.tabelle(ev.stufen_a(), C.ANSICHT_MITTEL)
    for plan in (None, dict(netz=NETZ, positionen=POS)):
        daten = P.bericht("Titel – ein „Test“ ≤ …", zeilen=[("a", 1)], plan=plan, legende="x", verdikte=["**fett** →"],
                          tabellen=[("Tabelle", kopf, zeilen), ("Wegweiser", ev.WEGWEISER_KOPF, ev.wegweiser())], fussnote="f")
        assert daten[:5] == b"%PDF-" and len(daten) > 1000
    assert P.latin1("„a“ – b …") == '"a" - b ...'
