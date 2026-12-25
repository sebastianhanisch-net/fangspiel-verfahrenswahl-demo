"""Lokale Prüfung gegen die Nachbar-Demos (nicht in der CI: dort gibt es die Nachbarordner nicht). Liest nur.

    python tools/nachbarn_pruefen.py

1. Die Zahlendateien: Regel A muss Zeile für Zeile der Datei von „Ortung alle k Züge“ entsprechen, Regel B der von „Die Fahrkarte verrät“.
2. Der Wegweiser: jeder Befund muss in der README der genannten Demo stehen (Textstellen unten)."""

import json
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import fvw_studie as S  # noqa: E402

OBEN = WURZEL.parent

# Ordner -> Textstellen, die in seiner README stehen müssen
BELEGE = {
    "fangspiel-baum-ring-demo": ["Auf einem Stadtplan ohne Rundwege (ein Baum) fängt ein Jäger jeden Flüchtigen", "kann ein Jäger den Fang nicht mehr erzwingen",
                                 "nicht für beliebige Netze mit Rundwegen", "Stehenbleiben ist erlaubt", "Der Jäger wählt seine Station"],
    "fangspiel-rueckwaerts-demo":["Alle 12113 zusammenhängenden Netze mit bis zu 8 Stationen", "auf jedem dieselbe Antwort",
                                   "Ein Jäger kann den Fang genau dann erzwingen", "Stehenbleiben ist erlaubt"],
    "fangspiel-mehrere-jaeger-demo": ["Dodekaeder-Plan", "reichen zwei Jäger nicht, drei fangen", "Sperrt man **eine** beliebige Strecke", "reichen zwei",
                                      "Netze bis 20 Stationen"],
    "fangspiel-unsichtbar-demo": ["Alle zusammenhängenden Netze mit 2 bis 7 Stationen (995", "ohne Sicht auf 535 mehr Jäger", "Seeds 9, 15, 16) 3 statt 2",
                                  "Stern mit drei Ästen der Länge 2"],
    "fangspiel-wuerfeln-demo": ["22/3 ≈ 7,33", "nur nie sofort zurück", "| blind | 31 (74)", "nicht die künftigen Würfe", "ist keine Frist",
                               "| nie sofort zurück | 7,33 (14) | 11 (21) | 35,67 (81) |"],
    "fangspiel-ortungstakt-demo": ["in 259 von 286 Fällen nichts", "bei k = 3 auf 3, ab k = 4 auf keinem", "Am besten liegt sie in Runde 1 auf 200 von 200",
                                   "Auf 8 von 200 Plänen", "jedes Mal um 1 Runde", "nicht bewiesen"],
    "fangspiel-verkehrsmittel-demo": ["auf **75 von 200** Plänen", "ohne sie auf **2**", "auf 33 Plänen", "auf 48 Plänen nichts",
                                      "dieselbe wie ohne Fahrkarte", "der Bus auf etwa der Hälfte", "Mit Diagonalen"],
}


def main() -> int:
    anzahl = fehler = 0

    def pruefe(name, ok):
        nonlocal anzahl, fehler
        anzahl += 1
        if not ok:
            fehler += 1
            print("ABWEICHUNG:", name)

    fot = json.loads((OBEN / "fangspiel-ortungstakt-demo" / "fot_messung.json").read_text(encoding="utf-8"))["zwoelf"]
    meine = S.datei()
    pruefe("Zahl der Zeilen Regel A", len(fot) == len(meine["a"]))
    for x, y in zip(meine["a"], fot):
        pruefe(f"Regel A, Seed {x[0]}", x == y)

    fvm = json.loads((OBEN / "fangspiel-verkehrsmittel-demo" / "fvm_zahlen.json").read_text(encoding="utf-8"))["werte"]
    for i, z in enumerate(meine["b"]):
        soll = [i + 1, fvm["ohne"][i][1], fvm["kette3"][i][1], fvm["jeder_zug"][i][1], fvm["sicht"][i][1], fvm["ohne"][i][0], fvm["kette3"][i][0]]
        pruefe(f"Regel B, Seed {i + 1}", z == soll)

    for ordner, stellen in BELEGE.items():
        readme = OBEN / ordner / "README.md"
        text = " ".join(readme.read_text(encoding="utf-8").split()) if readme.exists() else ""
        for stelle in stellen:
            pruefe(f"{ordner}: {stelle!r}", " ".join(stelle.split()) in text)

    print(f"GESAMT: {anzahl} Prüfungen, {fehler} Fehler")
    return int(fehler > 0)


if __name__ == "__main__":
    sys.exit(main())
