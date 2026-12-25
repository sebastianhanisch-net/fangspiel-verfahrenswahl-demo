"""Jede Zahl aus README, App, Schnellstart-Hilfen und Wegweiser.

Die Werte je Stadtplan stehen in fvw_zahlen.json (tests/test_studie.py rechnet eine Stichprobe neu). Die Fingerabdrücke unten sind aus den Zahlendateien der
Nachbar-Demos „Ortung alle k Züge“ (fot_messung.json, Feld zwoelf) und „Die Fahrkarte verrät“ (fvm_zahlen.json) gebildet und hier fest eingetragen, weil es die
Nachbarordner in der CI nicht gibt. Die Werte, die nur aus Nachbar-Demos stammen (fvw_constants), prüft lokal tools/nachbarn_pruefen.py gegen deren README."""

import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from streamlit.testing.v1 import AppTest

import fvw_constants as C
import fvw_evaluation as ev
import fvw_loeser as L
import fvw_netz as N
import fvw_studie as S

ROOT = Path(__file__).resolve().parent.parent
FINGERABDRUCK_A = "3edcd272ca7ccee0ae64c10b513cecdf32efd46b164b91e69973e2d6254e2602"
FINGERABDRUCK_B = "47489fcfad4dba3d8fa69f8dc838ae322d491837c638ccd035c17f6d11ffb7a3"


def fingerabdruck(zeilen):
    return hashlib.sha256(json.dumps(zeilen, separators=(",", ":")).encode("ascii")).hexdigest()


# --- Gleichheit mit den Nachbar-Demos ------------------------------------------------------------------------------------------------------

def test_rule_a_equals_the_file_of_the_tracking_interval_demo_row_by_row():
    """Seeds 1 bis 200: ohne Ortung, Takt 1 bis 8, eine Ortung in Runde 1 bis 8, ständige Sicht."""
    assert fingerabdruck(S.datei()["a"]) == FINGERABDRUCK_A
    z = S.zeilen_a()
    assert Counter(x["nie"] for x in z) == {5: 18, 6: 47, 7: 95, 8: 26, 9: 14}
    assert Counter(x["takt"][0] for x in z) == {3: 138, 4: 62}
    assert Counter(x["takt"][1] for x in z) == {4: 117, 5: 83}
    assert Counter(x["takt"][3] for x in z) == {5: 69, 6: 130, 7: 1}
    assert Counter(min(x["einmal"]) for x in z) == {3: 117, 4: 80, 5: 3}
    assert Counter(x["sicht"] for x in z) == {2: 138, 3: 62}


def test_rule_b_equals_the_file_of_the_ticket_demo_row_by_row():
    """Je Plan: ohne Meldung, Fahrkarte (3 Arten), Ortung nach jedem Zug, ständige Sicht (zwei Jäger); ohne und mit Fahrkarte (ein Jäger)."""
    assert fingerabdruck(S.datei()["b"]) == FINGERABDRUCK_B
    z = S.zeilen_b()
    assert Counter(x["nie"] for x in z) == {3: 3, 4: 59, 5: 66, 6: 53, 7: 6, 8: 13}
    assert Counter(x["karte"] for x in z) == {3: 39, 4: 131, 5: 28, 6: 2}
    assert Counter(x["jeder"] for x in z) == {2: 9, 3: 187, 4: 4}
    assert Counter(x["sicht"] for x in z) == {1: 9, 2: 187, 3: 4}
    assert Counter(x["nie_ein"] for x in z) == {None: 198, 9: 2}


# --- Kernbotschaft und Tabellen ------------------------------------------------------------------------------------------------------------

def test_headline_numbers():
    a = ev.stufen_a()
    assert [str(a[k].mittel.quantize(Decimal("0.1"), rounding="ROUND_HALF_UP")) for k in ("nie", "einmal", "jeder")] == ["6.9", "3.4", "3.3"]
    assert [ev.zahl(a[k].mittel) for k in ("nie", "einmal", "jeder")] == ["6,86", "3,43", "3,31"]


def test_table_rule_a():
    _, zeilen = ev.tabelle(ev.stufen_a(), C.ANSICHT_MITTEL)
    assert [z[1:] for z in zeilen] == [["6,86", "5 bis 9", "7"], ["5,66", "5 bis 7", "5"], ["4,42", "4 bis 5", "5"], ["3,43", "3 bis 5", "4"],
                                       ["3,31", "3 bis 4", "4"], ["2,31", "2 bis 3", "3"]]


def test_table_rule_b():
    _, zeilen = ev.tabelle(ev.stufen_b(), C.ANSICHT_MITTEL)
    assert [z[1:] for z in zeilen] == [["5,20", "3 bis 8", "6"], ["3,97", "3 bis 6", "4"], ["2,98", "2 bis 4", "3"], ["1,98", "1 bis 3", "2"]]
    _, beispiel = ev.tabelle(ev.stufen_b(), C.ANSICHT_BEISPIEL)
    assert [z[1:] for z in beispiel] == [["6", "5,20"], ["4", "3,97"], ["3", "2,98"], ["2", "1,98"]]


def test_one_report_against_the_others():
    a = ev.stufen_a()
    assert ev.vergleich(a["einmal"], a["jeder"]) == (0, 176, 24)
    assert ev.vergleich(a["einmal"], a["alle2"]) == (197, 3, 0)
    assert ev.vergleich(a["einmal"], a["nie"]) == (200, 0, 0)
    assert "176 von 200" in ev.satz_einmal_gegen_jeder() and "auf 24 langsamer (höchstens um 1 Runde)" in ev.satz_einmal_gegen_jeder()
    text = ev.satz_einmal_gegen_alle2()
    assert "Auf 197 von 200 Plänen ist sie schneller, auf 3 gleich, auf keinem langsamer" in text and "auf 197 Plänen so schnell wie eine einzige Ortung in Runde 2" in text


def test_ticket_counts():
    assert ev.fahrkarte_zaehlung() == (33, 48)
    assert ev.ein_jaeger_zaehlung() == (75, 2)
    assert "auf 33 von 200" in ev.satz_fahrkarte() and "auf 48 nichts" in ev.satz_fahrkarte()


def test_nesting_never_violated():
    a, b = ev.stufen_a(), ev.stufen_b()
    assert ev.verschachtelt_verletzungen(a, ev.KETTE_A) == 0 and ev.verschachtelt_verletzungen(a, ev.KETTE_EINMAL) == 0
    assert ev.verschachtelt_verletzungen(b, ev.KETTE_B) == 0


def test_round_and_interval_details():
    d = ev.ortungsdetails()
    assert d.erste_runde_beste == 200
    assert d.zweite_je_k == (200, 83, 3, 0, 0, 0, 0, 0)
    assert (d.zweite_gleich, d.zweite_faelle) == (259, 286)
    assert (d.seltener_schneller, d.seltener_ersparnis) == (8, 1)


# --- Wegweiser ------------------------------------------------------------------------------------------------------------------------------

def test_values_from_the_sister_demos_are_the_ones_named_there():
    assert (C.ABBAU_NETZE, C.ABBAU_STATIONEN) == (12113, 8)
    assert (C.SICHT_MEHR, C.SICHT_NETZE, C.SICHT_STATIONEN) == (535, 995, 7)
    assert C.DODEKAEDER_STATIONEN == 20
    assert C.WUERFEL_ZURUECK == (22, 3) and ev.zahl(ev.dezimal(22, 3)) == "7,33" and C.WUERFEL_BLIND == 31


def test_one_hunter_with_permanent_sight_fails_on_198_of_200_plans():
    """Deshalb wird Würfeln nicht für die Stadtpläne empfohlen."""
    fangbar = [seed for seed in range(1, C.PLAN_SEEDS_BIS + 1) if L.Spiel(S.netz_fuer(seed), 1).sicht() is not None]
    assert fangbar == [42, 137] and len(fangbar) == C.SICHT_EIN_JAEGER_PLAENE
    assert "auf 198 der 200 Stadtpläne" in ev.wegweiser()[4][3]


def test_signpost_has_eight_situations_each_pointing_to_a_demo():
    zeilen = ev.wegweiser()
    assert [z[4] for z in zeilen] == ["„Ein Jäger reicht nicht immer“", "„Vom Fang aus rückwärts“", "„Mehrere Jäger“", "„Das Netz räumen“", "„Würfeln hilft“",
                                      "„Ortung alle k Züge“", "„Die Fahrkarte verrät“", "„Ortung alle k Züge“"]
    assert "mindestens vier Stationen" in zeilen[0][2] and "nicht beliebige Netze mit Rundwegen" in zeilen[0][3]
    assert "der Bus auf etwa der Hälfte" in zeilen[6][3]
    befunde = [z[2] for z in zeilen[1:]]
    assert "12 113" in befunde[0] and "bis 8 Stationen" in befunde[0]
    assert "Zwei Jäger reichen nicht, drei schon" in befunde[1] and "reichen zwei" in befunde[1]
    assert "535 von 995" in befunde[2] and "2 bis 7 Stationen" in befunde[2]
    assert "höchstens 22/3 ≈ 7,33 Runden" in befunde[3] and "Stehen eingeschlossen: 31" in befunde[3]
    assert "259 von 286" in befunde[4] and "ab k = 4 kommt es auf keinem Plan" in befunde[4]
    assert "75 von 200" in befunde[5] and "ohne sie auf 2" in befunde[5]
    assert befunde[6] == "Auf keinem der 200 Pläne war eine spätere Runde besser"


def test_mini_instance_in_the_app_text():
    s = L.Spiel(N.pfad(9), 1)
    assert (s.sicht(), s.takt(1), min(s.einmal(r) for r in S.RUNDEN), s.takt(2), s.takt(4), s.ohne_ortung()) == (4, 5, 5, 6, 8, 8)


def test_street_counts_of_the_plans():
    assert ev.strecken_spanne() == (11, 17)


def test_preset_help_names_the_computed_numbers():
    a = ev.stufen_a()
    assert (a["nie"].beispiel, a["einmal"].beispiel, a["jeder"].beispiel) == (7, 4, 4)
    assert "ohne Ortung 7 Runden, mit einer Ortung 4, mit Ortung nach jedem Zug 4" in C.PRESET_HELP["Beispielplan 37"]
    assert "200 Stadtpläne mit 12 Stationen" in C.PRESET_HELP["Mittel über 200 Pläne"]


# --- Texte ----------------------------------------------------------------------------------------------------------------------------------

def _app_text():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.run()
    assert not at.exception
    teile = [e.value for art in (at.markdown, at.success, at.info, at.warning, at.caption) for e in art]
    teile += [t.value.to_string() for t in at.table]
    return " ".join(teile)


def test_app_texts_hold_the_measured_numbers():
    text = _app_text()
    for stueck in ("6,86", "3,43", "3,31", "3,55", "5,66", "4,42", "2,31", "5,20", "3,97", "2,98", "1,98", "197 von 200", "176 von 200", "33 von 200",
                   "auf 48 nichts", "12 113", "535 von 995", "22/3 ≈ 7,33", "198 der 200", "259 von 286", "75 von 200", "8 von 200", "11 bis 17 Strecken", "Seeds 9, 15 und 16",
                   "mit bekanntem Start 4 Runden"):
        assert stueck in text, stueck


def test_readme_numbers_come_from_the_computation():
    text = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
    for stueck in ("6,9", "3,4", "3,3", "6,86", "5,66", "4,42", "3,43", "3,31", "2,31", "5,20", "3,97", "2,98", "1,98", "176 von 200", "197 von 200",
                   "33 von 200", "auf 48", "12 113", "535 von 995", "22/3 ≈ 7,33", "198 von 200", "259 von 286", "75 von 200", "8 von 200", "11 bis 17", "438 Prüfungen"):
        assert stueck in text, stueck
    for k in ev.stufen_a().values():
        assert f"| {k.name} | {ev.zahl(k.mittel)} | {k.spanne[0]} bis {k.spanne[1]} | {k.beispiel} |" in text, k.name
    for k in ev.stufen_b().values():
        assert f"| {k.name} | {ev.zahl(k.mittel)} | {k.spanne[0]} bis {k.spanne[1]} | {k.beispiel} |" in text, k.name
