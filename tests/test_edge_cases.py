"""Randfälle: kaufmännisches Runden, Zahlentexte, Gleichstände, kleinste Netze und die Grenzen der Schnellstart-Eingaben."""

from decimal import Decimal

import pytest

import fvw_constants as C
import fvw_evaluation as ev
import fvw_netz as N
from fvw_loeser import NIE, Spiel


@pytest.mark.parametrize("zaehler,nenner,erwartet", [(595, 200, "2.98"), (883, 200, "4.42"), (1371, 200, "6.86"), (1, 8, "0.13"), (0, 7, "0.00"), (-685, 200, "-3.43")])
def test_half_up_rounding(zaehler, nenner, erwartet):
    assert ev.dezimal(zaehler, nenner) == Decimal(erwartet)


def test_number_and_round_texts():
    assert ev.zahl(Decimal("3.40")) == "3,40" and ev.zahl(12113) == "12 113" and ev.zahl(995) == "995"
    assert ev.runden(1) == "1 Runde" and ev.runden(2) == "2 Runden" and ev.runden(0) == "0 Runden"


def test_stufe_statistics_on_hand_values():
    s = ev.Stufe("x", "x", tuple([3, 5, 4] + [2] * 34))
    assert s.plaene == 37 and s.summe == 80 and s.mittel == Decimal("2.16") and s.spanne == (2, 5) and s.beispiel == 2


def test_comparison_and_nesting_counts_on_hand_values():
    a, b = ev.Stufe("a", "a", (3, 4, 5, 6)), ev.Stufe("b", "b", (4, 4, 4, 7))
    assert ev.vergleich(a, b) == (2, 1, 1)
    assert ev.verschachtelt_verletzungen({"a": a, "b": b}, ("a", "b")) == 2
    assert ev.verschachtelt_verletzungen({"a": a, "b": b}, ("b", "a")) == 1


def test_no_secure_catch_is_reported_as_none_not_as_a_large_number():
    netz = N.netz_aus(4, [])                                 # vier Stationen ohne Strecken: er darf stehen, der Jäger kommt nirgends hin
    spiel = Spiel(netz, 1)
    assert spiel.ohne_ortung() is None and spiel.takt(1) is None and spiel.einmal(1) is None and spiel.sicht() is None and NIE == 250


def test_a_fugitive_who_cannot_move_is_caught_under_rule_b():
    netz = N.netz_aus(4, [])
    assert Spiel(netz, 1, zwang=True).ohne_ortung() == 1     # er muss ziehen und kann nicht: nach der ersten Runde gefangen
    zwei = N.netz_aus(2, [(0, 1)])
    assert Spiel(zwei, 1, zwang=True).sicht() == 1           # er kann nur auf die Station des Jägers ausweichen, also nirgends hin


def test_data_file_is_utf8_with_unix_line_ends():
    from fvw_studie import DATEI

    roh = DATEI.read_bytes()
    assert b"\r" not in roh
    roh.decode("utf-8")


def test_constants_of_the_plan_set():
    assert (C.ZEILEN, C.SPALTEN, C.STATIONEN, C.JAEGER, C.PLAN_SEEDS_BIS, C.BEISPIEL_SEED) == (3, 4, 12, 2, 200, 37)
