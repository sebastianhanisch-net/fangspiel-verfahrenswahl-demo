"""Kern: die Handzahlen der Mini-Instanz (Weg mit 9 Stationen, ein Jäger), der Beispielplan, Netz und Zufall, Eigenschaften des Lösers."""

import pytest

import fvw_constants as C
import fvw_netz as N
from fvw_loeser import Spiel
from fvw_rng import SplitMix64
from fvw_studie import netz_fuer, plan_a, plan_b

WEG9 = N.pfad(9)


def test_splitmix64_known_values():
    zufall = SplitMix64(0)
    assert [zufall.next() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_path_of_nine_stations_ladder():
    """Handrechnung an den Enden: bekannter Start, Jäger in die Mitte (4), Flüchtiger 4 Strecken weit; ohne Ortung von einem Ende zum anderen (8 Strecken)."""
    s = Spiel(WEG9, 1)
    assert s.sicht() == 4
    assert s.takt(1) == 5
    assert min(s.einmal(r) for r in range(1, 9)) == 5
    assert s.takt(2) == 6
    assert s.takt(4) == 8
    assert s.ohne_ortung() == 8


def test_two_stations_and_one_station():
    zwei = N.netz_aus(2, [(0, 1)])
    assert Spiel(zwei, 1).ohne_ortung() == 1 and Spiel(zwei, 1).takt(1) == 1 and Spiel(zwei, 1).sicht() == 1
    # decken die Jäger jede Station, kann der Flüchtige keine wählen: Fang in 0 Runden
    assert Spiel((1, []), 1).ohne_ortung() == 0 and Spiel((1, []), 1).sicht() == 0
    assert Spiel(zwei, 2).ohne_ortung() == 0


def test_disconnected_net_is_never_secure_with_one_hunter():
    netz = N.netz_aus(2, [])
    assert Spiel(netz, 1).ohne_ortung() is None and Spiel(netz, 1).takt(2) is None and Spiel(netz, 1).sicht() is None
    assert Spiel(netz, 2).ohne_ortung() == 0


def test_triangle_needs_two_hunters_when_nobody_reports():
    dreieck = N.netz_aus(3, [(0, 1), (1, 2), (0, 2)])
    assert Spiel(dreieck, 1).ohne_ortung() is None
    assert Spiel(dreieck, 2).ohne_ortung() == 1
    assert Spiel(dreieck, 1).sicht() == 1


def test_periodic_fixpoint_and_truncated_reports_agree():
    """takt() kürzt bei sicherem Fang ohne Ortung auf endlich viele Ortungen; der periodische Fixpunkt muss dasselbe ergeben."""
    netz = netz_fuer(C.BEISPIEL_SEED)
    spiel = Spiel(netz, C.JAEGER)
    for k in (1, 2, 3, 4):
        phasen = [spiel._leer() for _ in range(k)]
        geaendert = True
        while geaendert:
            geaendert = False
            for p in range(k - 1, -1, -1):
                neu = spiel._runde(phasen[(p + 1) % k], p == k - 1)
                geaendert |= bool((neu != phasen[p]).any())
                phasen[p] = neu
        assert spiel._start(phasen[0]) == spiel.takt(k), k


def test_example_plan_values():
    a = plan_a(netz_fuer(C.BEISPIEL_SEED))
    assert a == {"nie": 7, "takt": [4, 5, 6, 5, 6, 7, 7, 7], "einmal": [4, 5, 6, 5, 6, 7, 7, 7], "sicht": 3}
    b = plan_b(netz_fuer(C.BEISPIEL_SEED), C.BEISPIEL_SEED)
    assert b == {"nie": 6, "karte": 4, "jeder": 3, "sicht": 2, "nie_ein": None, "karte_ein": 9}


def test_city_plan_is_connected_and_reproducible():
    for seed in range(1, 201):
        n, strecken = netz_fuer(seed)
        assert n == 12 and strecken == sorted(strecken) and netz_fuer(seed) == (n, strecken)
        erreicht = {0}
        for _ in range(n):
            erreicht |= {v for u, v, _ in strecken if u in erreicht} | {u for u, v, _ in strecken if v in erreicht}
        assert len(erreicht) == n, seed
    assert len(netz_fuer(C.BEISPIEL_SEED)[1]) == 13


def test_three_transport_types_on_the_example_plan():
    netz = netz_fuer(C.BEISPIEL_SEED)
    karte = N.drei_verkehrsmittel(netz, C.BEISPIEL_SEED)
    assert [(u, v) for u, v, _ in karte[1]] == [(u, v) for u, v, _ in netz[1]]
    assert [sum(a == art for _, _, a in karte[1]) for art in (0, 1, 2)] == [7, 3, 3]


@pytest.mark.parametrize("seed", [1, 2, 37, 200])
def test_more_information_never_hurts(seed):
    a = plan_a(netz_fuer(seed))
    assert a["sicht"] <= a["takt"][0] <= a["takt"][1] <= a["takt"][3] <= a["takt"][7] <= a["nie"]
    assert all(a["takt"][0] <= e <= a["nie"] for e in a["einmal"])
    b = plan_b(netz_fuer(seed), seed)
    assert b["sicht"] <= b["jeder"] <= b["karte"] <= b["nie"]


def test_renumbering_the_stations_changes_nothing():
    netz = netz_fuer(5)
    perm = [7, 2, 11, 0, 9, 4, 1, 8, 3, 10, 5, 6]
    neu = (12, sorted((min(perm[u], perm[v]), max(perm[u], perm[v]), a) for u, v, a in netz[1]))
    for spiel in (dict(), dict(zwang=True)):
        x, y = Spiel(netz, 2, **spiel), Spiel(neu, 2, **spiel)
        assert x.ohne_ortung() == y.ohne_ortung() and x.takt(1) == y.takt(1) and x.sicht() == y.sicht()
