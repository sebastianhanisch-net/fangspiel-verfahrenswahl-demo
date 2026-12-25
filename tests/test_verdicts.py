"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text und jede Grenze der Art. Bei „mittel“ sind die Eingaben Summen über die Pläne."""

import fvw_constants as C
import fvw_evaluation as ev

MITTEL, BEISPIEL = C.ANSICHT_MITTEL, C.ANSICHT_BEISPIEL


def test_mean_first_report_takes_almost_all():
    art, text = ev.verdict_ortung(1371, 686, 662, MITTEL, 200)
    assert art == "success"
    assert "im Mittel 6,86 Runden" in text and "des Flüchtigen 3,43" in text and "jedem Zug 3,31" in text
    assert "Von den 3,55 Runden" in text and "holt die eine Ortung 3,43." in text


def test_mean_threshold_of_ninety_percent_is_inclusive():
    assert ev.verdict_ortung(100, 10, 0, MITTEL, 10)[0] == "success"          # genau 90 %
    art, text = ev.verdict_ortung(100, 11, 0, MITTEL, 10)                    # 89 %
    assert art == "info" and "einen Teil" in text and "holt die eine Ortung 8,90." in text


def test_mean_without_effect_of_information():
    art, text = ev.verdict_ortung(50, 50, 50, MITTEL, 10)
    assert art == "warning" and "Hier ändert die Ortung die mittlere Fangzeit nicht" in text and "Von den" not in text


def test_example_one_report_as_good_as_every_move():
    art, text = ev.verdict_ortung(7, 4, 4, BEISPIEL, 1)
    assert art == "success" and "ohne Ortung 7 Runden" in text and "mit einer Ortung 4" in text and "nach jedem Zug 4." in text


def test_example_one_report_takes_a_part_or_nothing():
    art, text = ev.verdict_ortung(9, 6, 4, BEISPIEL, 1)
    assert art == "info" and "holt 3 von 5 Runden" in text
    art, text = ev.verdict_ortung(9, 9, 4, BEISPIEL, 1)
    assert art == "warning" and "bringt die eine Ortung nichts" in text
    art, text = ev.verdict_ortung(1, 1, 1, BEISPIEL, 1)
    assert art == "warning" and "ändert die Ortung nichts" in text and "ohne Ortung 1 Runde," in text


def test_verdict_of_the_data_for_both_views():
    art, text = ev.verdict_kern(MITTEL)
    assert art == "success" and "6,86" in text and "3,43" in text and "3,31" in text
    art, text = ev.verdict_kern(BEISPIEL)
    assert art == "success" and "ohne Ortung 7 Runden" in text and "mit einer Ortung 4" in text
