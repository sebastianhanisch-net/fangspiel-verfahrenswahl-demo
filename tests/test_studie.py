"""Die Zahlendatei: Aufbau, die ersten zehn Stadtpläne neu gerechnet, Eigenschaften über alle 200."""

import pytest

import fvw_constants as C
import fvw_studie as S


def test_file_holds_exactly_the_200_plans_in_order():
    d = S.datei()
    assert [z[0] for z in d["a"]] == list(range(1, C.PLAN_SEEDS_BIS + 1))
    assert [z[0] for z in d["b"]] == list(range(1, C.PLAN_SEEDS_BIS + 1))
    for z in S.zeilen_a():
        assert len(z["takt"]) == len(S.TAKTE) and len(z["einmal"]) == len(S.RUNDEN)
        assert all(isinstance(w, int) for w in [z["nie"], z["sicht"], *z["takt"], *z["einmal"]])
    for z in S.zeilen_b():
        assert all(isinstance(z[f], int) for f in ("nie", "karte", "jeder", "sicht"))


@pytest.mark.parametrize("seed", range(1, 11))
def test_first_ten_plans_recomputed(seed):
    assert S.datei()["a"][seed - 1] == S.zeile_a(seed)
    assert S.datei()["b"][seed - 1] == S.zeile_b(seed)


def test_no_plan_needs_more_than_eight_rounds_of_reports():
    """Die einzige Ortung wird nur für Runde 1 bis 8 gerechnet: ohne jede Ortung dauert der Fang höchstens 9 Runden, eine Meldung in Runde 9 käme zu spät."""
    assert max(z["nie"] for z in S.zeilen_a()) == 9


def test_more_information_never_slower_on_any_plan():
    for z in S.zeilen_a():
        assert z["sicht"] <= z["takt"][0] <= min(z["einmal"]) <= z["nie"], z["seed"]
        assert all(z["takt"][k - 1] <= z["takt"][2 * k - 1] for k in (1, 2, 3, 4)) and z["takt"][7] <= z["nie"], z["seed"]
    for z in S.zeilen_b():
        assert z["sicht"] <= z["jeder"] <= z["karte"] <= z["nie"], z["seed"]
        if z["nie_ein"] is not None:
            assert z["karte_ein"] is not None and z["karte_ein"] <= z["nie_ein"], z["seed"]
