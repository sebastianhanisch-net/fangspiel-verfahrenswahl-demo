"""Erzeugt und prüft die Zahlendatei fvw_zahlen.json. Aufruf (im Demo-Ordner oder von überall):

    python tools/fvw_messung.py             rechnet alle Stadtpläne und schreibt die Datei (einige Minuten)
    python tools/fvw_messung.py --pruefen   rechnet alles neu und vergleicht mit der Datei, ändert nichts

tests/test_studie.py rechnet die ersten zehn Stadtpläne neu."""

import json
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import fvw_constants as C  # noqa: E402
import fvw_studie as S  # noqa: E402


def rechne() -> dict:
    start = time.time()
    a, b = [], []
    for seed in range(1, C.PLAN_SEEDS_BIS + 1):
        a.append(S.zeile_a(seed))
        b.append(S.zeile_b(seed))
        if seed % 20 == 0:
            print(f"Seed {seed} nach {time.time() - start:.0f} s", flush=True)
    return {"a": a, "b": b}


def text(daten: dict) -> str:
    def block(name):
        return f'  "{name}": [\n' + ",\n".join("    " + json.dumps(z, separators=(",", ":")) for z in daten[name]) + "\n  ]"

    beschreibung = ("Je Stadtplan (12 Stationen) eine Zeile. a (Stehen erlaubt, zwei Jäger): Zufalls-Seed, Fangzeit ohne Ortung, mit Ortung alle k = 1 bis 8 Züge, "
                    "mit einer einzigen Ortung in Runde 1 bis 8, mit ständiger Sicht. b (er muss ziehen): Zufalls-Seed, ohne Meldung, mit Fahrkarte, "
                    "mit Ortung nach jedem Zug, mit ständiger Sicht (je zwei Jäger), ohne Meldung und mit Fahrkarte (je ein Jäger). null: nie sicher. "
                    "Erzeugt von tools/fvw_messung.py.")
    return '{\n  "beschreibung": ' + json.dumps(beschreibung, ensure_ascii=False) + ",\n" + block("a") + ",\n" + block("b") + "\n}\n"


def main(argumente) -> int:
    daten = rechne()
    if "--pruefen" in argumente:
        alt = json.loads(S.DATEI.read_text(encoding="utf-8"))
        fehler = sum(x != y for name in ("a", "b") for x, y in zip(daten[name], alt[name]))
        fehler += sum(abs(len(daten[name]) - len(alt[name])) for name in ("a", "b"))
        print(f"GESAMT: {2 * C.PLAN_SEEDS_BIS} Zeilen geprüft, {fehler} Abweichungen")
        return int(fehler > 0)
    S.DATEI.write_text(text(daten), encoding="utf-8", newline="\n")
    print(f"geschrieben: {S.DATEI}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
