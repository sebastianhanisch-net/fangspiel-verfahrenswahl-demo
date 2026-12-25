"""Konstanten: Stadtplan-Maße, Planmenge, Werte aus den Nachbar-Demos, Schnellstart."""

# Stadtplan auf dem Raster
ZEILEN, SPALTEN = 3, 4
STATIONEN = ZEILEN * SPALTEN
JAEGER = 2
PLAN_SEEDS_BIS = 200           # Stadtpläne aus den Zufalls-Seeds 1 bis 200 (gemeinsame Planmenge der Demo-Reihe)
BEISPIEL_SEED = 37

# --- Werte, die aus den genannten Demos stammen und hier NICHT nachgerechnet werden (tools/nachbarn_pruefen.py vergleicht sie mit deren README) -------------
ABBAU_NETZE = 12113            # „Vom Fang aus rückwärts“: zusammenhängende Netze bis 8 Stationen, Abbauprobe und Rechnung gleich
ABBAU_STATIONEN = 8
DODEKAEDER_STATIONEN = 20      # „Mehrere Jäger“: zwei Jäger reichen nicht, drei schon; eine gesperrte Strecke: zwei
SICHT_MEHR = 535               # „Das Netz räumen“: so viele der zusammenhängenden Netze mit 2 bis 7 Stationen brauchen ohne Sicht mehr Jäger
SICHT_NETZE = 995
SICHT_STATIONEN = 7
WUERFEL_ZURUECK = (22, 3)      # „Würfeln hilft“: 7er-Stern, nie sofort zurück, ab der Mitte höchstens 22/3 Runden im Mittel
WUERFEL_BLIND = 31             # derselbe Stern, blind gewürfelt

# --- Eigene Zahl außerhalb der Zahlendatei (tests/test_claims.py rechnet sie nach) ------------------------------------------------------------------------
SICHT_EIN_JAEGER_PLAENE = 2    # Stadtpläne (Seeds 42 und 137), auf denen ein Jäger mit ständiger Sicht sicher fängt

# --- Schnellstart ----------------------------------------------------------------------------------------------------------------------------
ANSICHT_MITTEL, ANSICHT_BEISPIEL = "mittel", "beispiel"
DEFAULT_ANSICHT = ANSICHT_MITTEL
ANSICHT_NAMEN = {ANSICHT_MITTEL: "Mittel über 200 Pläne", ANSICHT_BEISPIEL: "Beispielplan 37"}

PRESETS = {
    "Mittel über 200 Pläne": {"ansicht": ANSICHT_MITTEL},
    "Beispielplan 37": {"ansicht": ANSICHT_BEISPIEL},
}
PRESET_HELP = {
    "Mittel über 200 Pläne": "200 Stadtpläne mit 12 Stationen und zwei Jäger: mittlere Fangzeit und Spanne je Stufe.",
    "Beispielplan 37": "Ein Stadtplan (Zufalls-Seed 37): ohne Ortung 7 Runden, mit einer Ortung 4, mit Ortung nach jedem Zug 4.",
}
