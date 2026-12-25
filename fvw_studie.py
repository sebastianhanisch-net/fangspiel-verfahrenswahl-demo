"""Die Kennzahlen eines Stadtplans und die eingefrorene Zahlendatei fvw_zahlen.json.

Erzeugt wird die Datei mit `python tools/fvw_messung.py`; die App liest sie nur und rechnet nichts. Dieses Modul braucht den Löser nur zum Rechnen,
deshalb wird er erst in den Rechenfunktionen importiert."""

import json
from functools import lru_cache
from pathlib import Path

import fvw_constants as C
from fvw_netz import drei_verkehrsmittel, stadt

DATEI = Path(__file__).resolve().parent / "fvw_zahlen.json"
TAKTE = tuple(range(1, 9))            # Ortung alle k Züge, k = 1 … 8
RUNDEN = tuple(range(1, 9))           # eine einzige Ortung in Runde r = 1 … 8
FELDER_A = ("seed", "nie", "takt", "einmal", "sicht")
FELDER_B = ("seed", "nie", "karte", "jeder", "sicht", "nie_ein", "karte_ein")


def netz_fuer(seed: int):
    return stadt(C.ZEILEN, C.SPALTEN, seed)


def plan_a(netz) -> dict:
    """Regel A (Stehen erlaubt), zwei Jäger: ohne Ortung, alle k Züge, eine einzige Ortung in Runde r, ständige Sicht."""
    from fvw_loeser import Spiel

    spiel = Spiel(netz, C.JAEGER)
    return {"nie": spiel.ohne_ortung(), "takt": [spiel.takt(k) for k in TAKTE], "einmal": [spiel.einmal(r) for r in RUNDEN], "sicht": spiel.sicht()}


def plan_b(netz, seed: int) -> dict:
    """Regel B (er muss ziehen), zwei Jäger: ohne Meldung, mit Fahrkarte, mit Ortung nach jedem Zug, ständige Sicht; dazu ohne und mit Fahrkarte für EINEN Jäger."""
    from fvw_loeser import Spiel

    karte = drei_verkehrsmittel(netz, seed)
    ohne = Spiel(netz, C.JAEGER, zwang=True)
    return {
        "nie": ohne.ohne_ortung(),
        "karte": Spiel(karte, C.JAEGER, zwang=True, karte=True).ohne_ortung(),
        "jeder": ohne.takt(1),
        "sicht": ohne.sicht(),
        "nie_ein": Spiel(netz, 1, zwang=True).ohne_ortung(),
        "karte_ein": Spiel(karte, 1, zwang=True, karte=True).ohne_ortung(),
    }


def zeile_a(seed: int) -> list:
    werte = plan_a(netz_fuer(seed))
    return [seed] + [werte[f] for f in FELDER_A[1:]]


def zeile_b(seed: int) -> list:
    werte = plan_b(netz_fuer(seed), seed)
    return [seed] + [werte[f] for f in FELDER_B[1:]]


@lru_cache(maxsize=1)
def datei() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


def zeilen_a() -> tuple:
    """Regel A je Stadtplan als dict (Zufalls-Seeds aufsteigend)."""
    return tuple(dict(zip(FELDER_A, z)) for z in datei()["a"])


def zeilen_b() -> tuple:
    return tuple(dict(zip(FELDER_B, z)) for z in datei()["b"])
