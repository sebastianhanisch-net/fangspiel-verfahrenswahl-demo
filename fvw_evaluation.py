"""Kennzahlen aus der Zahlendatei, Tabellen, Wegweiser und Verdikte. Alle Rechnungen mit ganzen Zahlen, gerundet wird erst für die Anzeige.

Hier wird nichts neu gerechnet: die App zeigt, was fvw_zahlen.json enthält (erzeugt von tools/fvw_messung.py), und die genannten Werte aus den Nachbar-Demos."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache

import fvw_constants as C
import fvw_studie as S

# --- Zahlen und Text -----------------------------------------------------------------------------------------------------------------------


def dezimal(zaehler: int, nenner: int, stellen: int = 2) -> Decimal:
    """zaehler / nenner, kaufmännisch gerundet (2,975 -> 2,98); ganze Zahlen rein, deshalb auf jedem Rechner gleich."""
    return (Decimal(zaehler) / Decimal(nenner)).quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_HALF_UP)


def zahl(wert) -> str:
    """Dezimalkomma für Anzeigetexte; Zahlen ab 1000 mit schmalem Zwischenraum."""
    if isinstance(wert, int) and wert >= 10000:
        return f"{wert // 1000} {wert % 1000:03d}"
    return str(wert).replace(".", ",")


def runden(wert) -> str:
    return "1 Runde" if wert == 1 else f"{zahl(wert)} Runden"


# --- Die Stufen ----------------------------------------------------------------------------------------------------------------------------

# (Schlüssel, Anzeigetext, Wert eines Stadtplans); Reihenfolge = vom wenigsten zum meisten Wissen
STUFEN_A = (
    ("nie", "nichts", lambda z: z["nie"]),
    ("alle4", "Standort alle 4 Züge", lambda z: z["takt"][3]),
    ("alle2", "Standort alle 2 Züge", lambda z: z["takt"][1]),
    ("einmal", "Standort einmal (am besten gleich nach dem ersten Zug)", lambda z: min(z["einmal"])),
    ("jeder", "Standort nach jedem Zug", lambda z: z["takt"][0]),
    ("sicht", "ständige Sicht (Start bekannt)", lambda z: z["sicht"]),
)
STUFEN_B = (
    ("nie", "nichts", lambda z: z["nie"]),
    ("karte", "je Zug das Verkehrsmittel, nicht den Ort", lambda z: z["karte"]),
    ("jeder", "Standort nach jedem Zug", lambda z: z["jeder"]),
    ("sicht", "ständige Sicht (Start bekannt)", lambda z: z["sicht"]),
)


@dataclass(frozen=True)
class Stufe:
    schluessel: str
    name: str
    werte: tuple          # Fangzeit je Stadtplan, Zufalls-Seeds 1 bis 200

    @property
    def plaene(self):
        return len(self.werte)

    @property
    def summe(self):
        return sum(self.werte)

    @property
    def mittel(self) -> Decimal:
        return dezimal(self.summe, self.plaene)

    @property
    def spanne(self):
        return min(self.werte), max(self.werte)

    @property
    def beispiel(self):
        return self.werte[C.BEISPIEL_SEED - 1]


def _stufen(definition, zeilen):
    return {k: Stufe(k, name, tuple(f(z) for z in zeilen)) for k, name, f in definition}


@lru_cache(maxsize=1)
def stufen_a() -> dict:
    return _stufen(STUFEN_A, S.zeilen_a())


@lru_cache(maxsize=1)
def stufen_b() -> dict:
    return _stufen(STUFEN_B, S.zeilen_b())


def vergleich(a: Stufe, b: Stufe):
    """Auf wie vielen Plänen ist a schneller als b, gleich, langsamer?"""
    schneller = sum(x < y for x, y in zip(a.werte, b.werte))
    gleich = sum(x == y for x, y in zip(a.werte, b.werte))
    return schneller, gleich, a.plaene - schneller - gleich


def verschachtelt_verletzungen(stufen: dict, kette) -> int:
    """Wie oft ist eine Stufe mit mehr Wissen (später in der Kette) langsamer als die davor? Muss 0 sein, wenn die eine in der anderen enthalten ist."""
    return sum(y > x for a, b in zip(kette, kette[1:]) for x, y in zip(stufen[a].werte, stufen[b].werte))


KETTE_A = ("nie", "alle4", "alle2", "jeder", "sicht")          # jede Ortungsmenge ist in der nächsten enthalten
KETTE_EINMAL = ("nie", "einmal", "jeder")
KETTE_B = ("nie", "karte", "jeder", "sicht")


@dataclass(frozen=True)
class Ortungsdetails:
    """Kennzahlen zu Ortungsrunde und Ortungsabstand (Regel A)."""
    erste_runde_beste: int      # Pläne, auf denen die eine Ortung in Runde 1 so gut ist wie die beste Runde
    zweite_je_k: tuple          # je k = 1 … 8: Pläne, auf denen vor dem Fang eine zweite Meldung möglich ist (Fangzeit > 2k)
    zweite_gleich: int          # Paare (Plan, k) mit möglicher zweiter Meldung, bei denen sie nichts ändert (Takt k = eine Ortung in Runde k)
    zweite_faelle: int
    seltener_schneller: int     # Pläne mit einem Paar a < b, bei dem Ortung alle b Züge schneller ist als alle a
    seltener_ersparnis: int     # größte Ersparnis eines solchen Paars in Runden


@lru_cache(maxsize=1)
def ortungsdetails() -> Ortungsdetails:
    z = S.zeilen_a()
    ks = S.TAKTE
    mehr = [(p, k) for p in z for k in ks if p["takt"][k - 1] > 2 * k]
    return Ortungsdetails(
        erste_runde_beste=sum(p["einmal"][0] == min(p["einmal"]) for p in z),
        zweite_je_k=tuple(sum(p["takt"][k - 1] > 2 * k for p in z) for k in ks),
        zweite_gleich=sum(p["takt"][k - 1] == p["einmal"][k - 1] for p, k in mehr),
        zweite_faelle=len(mehr),
        seltener_schneller=sum(any(p["takt"][b - 1] < p["takt"][a - 1] for a in ks for b in ks if a < b) for p in z),
        seltener_ersparnis=max((p["takt"][a - 1] - p["takt"][b - 1] for p in z for a in ks for b in ks if a < b), default=0),
    )


def fahrkarte_zaehlung():
    """(Pläne: Fahrkarte so viel wert wie der Standort nach jedem Zug, Pläne: Fahrkarte nichts wert)."""
    z = S.zeilen_b()
    return sum(p["karte"] == p["jeder"] for p in z), sum(p["karte"] == p["nie"] for p in z)


def ein_jaeger_zaehlung():
    """Ein Jäger unter Regel B: auf wie vielen Plänen fängt er sicher, mit Fahrkarte und ohne?"""
    z = S.zeilen_b()
    return sum(p["karte_ein"] is not None for p in z), sum(p["nie_ein"] is not None for p in z)


# --- Verdikt -------------------------------------------------------------------------------------------------------------------------------


def verdict_ortung(nie, einmal, jeder, ansicht: str, anzahl: int) -> tuple[str, str]:
    """Die Antwort auf die Kernfrage. nie, einmal, jeder: bei „mittel“ die SUMMEN über `anzahl` Pläne, bei „beispiel“ die Fangzeiten des einen Plans
    (anzahl = 1). Rein: die App ruft st.<Art>(Text), der Test prüft jede Zahl im Text an handgesetzten Werten."""
    if ansicht == C.ANSICHT_MITTEL:
        m = lambda x: zahl(dezimal(x, anzahl))
        saetze = (f"Ohne Ortung dauert der sichere Fang im Mittel {m(nie)} Runden, mit einer einzigen Ortung gleich nach dem ersten Zug des Flüchtigen "
                  f"{m(einmal)}, mit Ortung nach jedem Zug {m(jeder)}.")
        if nie <= jeder:
            return "warning", f"**Hier ändert die Ortung die mittlere Fangzeit nicht.** {saetze}"
        anteil = f"Von den {m(nie - jeder)} Runden zwischen „nichts“ und „nach jedem Zug“ holt die eine Ortung {m(nie - einmal)}."
        if 10 * (nie - einmal) >= 9 * (nie - jeder):
            return "success", f"**Die erste Meldung holt fast alles.** {saetze} {anteil}"
        return "info", f"**Die erste Meldung holt einen Teil.** {saetze} {anteil}"
    saetze = f"Auf dem Beispielplan: ohne Ortung {runden(nie)}, mit einer Ortung {zahl(einmal)}, mit Ortung nach jedem Zug {zahl(jeder)}."
    if nie <= jeder:
        return "warning", f"**Hier ändert die Ortung nichts.** {saetze}"
    if einmal <= jeder:
        return "success", f"**Hier ist die eine Ortung so viel wert wie die Ortung nach jedem Zug.** {saetze}"
    if einmal >= nie:
        return "warning", f"**Hier bringt die eine Ortung nichts, erst häufiges Orten hilft.** {saetze}"
    return "info", f"**Die eine Ortung holt {nie - einmal} von {nie - jeder} Runden.** {saetze}"


def verdict_kern(ansicht: str) -> tuple[str, str]:
    """Das Verdikt aus den Daten der Zahlendatei für die gewählte Ansicht."""
    a = stufen_a()
    if ansicht == C.ANSICHT_MITTEL:
        return verdict_ortung(a["nie"].summe, a["einmal"].summe, a["jeder"].summe, ansicht, a["nie"].plaene)
    return verdict_ortung(a["nie"].beispiel, a["einmal"].beispiel, a["jeder"].beispiel, ansicht, 1)


# --- Sätze unter den Tabellen -------------------------------------------------------------------------------------------------------------


def satz_einmal_gegen_alle2() -> str:
    a = stufen_a()
    schneller, gleich, langsamer = vergleich(a["einmal"], a["alle2"])
    so = "keinem" if langsamer == 0 else zahl(langsamer)
    wie_runde_zwei = sum(z["takt"][1] == z["einmal"][1] for z in S.zeilen_a())
    return (f"Eine einzige Ortung liegt vor „alle 2 Züge“: Auf {schneller} von {a['einmal'].plaene} Plänen ist sie schneller, auf {gleich} gleich, "
            f"auf {so} langsamer. Der Unterschied: Die einzige Ortung kommt schon in Runde 1. „alle 2 Züge“ ist auf {wie_runde_zwei} Plänen so schnell wie eine einzige Ortung in Runde 2. "
            "Die Stufen sind nicht ineinander enthalten: Die Meldung in Runde 1 gehört nicht zu den Meldungen „alle 2 Züge“ (Runden 2, 4, …).")


def satz_einmal_gegen_jeder() -> str:
    a = stufen_a()
    _, gleich, langsamer = vergleich(a["einmal"], a["jeder"])
    mehr = max(x - y for x, y in zip(a["einmal"].werte, a["jeder"].werte))
    return (f"Auf {gleich} von {a['einmal'].plaene} Plänen ist eine einzige Ortung so schnell wie die Ortung nach jedem Zug, auf {langsamer} langsamer "
            f"(höchstens um {runden(mehr)}).")


def satz_fahrkarte() -> str:
    so_gut, nichts = fahrkarte_zaehlung()
    n = stufen_b()["nie"].plaene
    return (f"Die Fahrkarte ist auf {so_gut} von {n} Plänen so viel wert wie der Standort nach jedem Zug und auf {nichts} nichts.")


# --- Tabellen ------------------------------------------------------------------------------------------------------------------------------


def tabelle(stufen: dict, ansicht: str):
    """Kopf und Zeilen der Stufentabelle: bei „mittel“ Mittel, Spanne und Beispielplan, bei „beispiel“ nur der Beispielplan."""
    if ansicht == C.ANSICHT_MITTEL:
        kopf = ["Was die Jäger erfahren", "Mittel (Runden)", "Spanne", "Beispielplan 37"]
        zeilen = [[s.name, zahl(s.mittel), f"{s.spanne[0]} bis {s.spanne[1]}", str(s.beispiel)] for s in stufen.values()]
    else:
        kopf = ["Was die Jäger erfahren", "Beispielplan 37 (Runden)", "Mittel über 200 Pläne"]
        zeilen = [[s.name, str(s.beispiel), zahl(s.mittel)] for s in stufen.values()]
    return kopf, zeilen


def balken(stufen: dict, ansicht: str):
    """(Name, Balkenlänge, Beschriftung) je Stufe; die Balkenlänge ist eine Gleitkommazahl nur fürs Bild."""
    if ansicht == C.ANSICHT_MITTEL:
        return [(s.name, float(s.mittel), f"{zahl(s.mittel)} ({s.spanne[0]} bis {s.spanne[1]})") for s in stufen.values()]
    return [(s.name, float(s.beispiel), runden(s.beispiel)) for s in stufen.values()]


# --- Wegweiser -----------------------------------------------------------------------------------------------------------------------------

WEGWEISER_KOPF = ["Lage", "Was man nimmt", "Befund", "Voraussetzung", "Demo"]


def wegweiser() -> list:
    """Eine Zeile je Lage. Werte der Ortung und der Fahrkarte kommen aus der Zahlendatei dieser Demo, die übrigen aus den genannten Demos (fvw_constants)."""
    d = ortungsdetails()
    karte_ein, nie_ein = ein_jaeger_zaehlung()
    n = stufen_a()["nie"].plaene
    z, q = C.WUERFEL_ZURUECK
    wuerfel = f"{z}/{q} ≈ {zahl(dezimal(z, q))}"
    ohne_einen = n - C.SICHT_EIN_JAEGER_PLAENE      # Pläne, auf denen ein Jäger auch mit ständiger Sicht nicht sicher fängt
    erste = "Auf keinem der 200 Pläne war eine spätere Runde besser" if d.erste_runde_beste == n else f"Auf {d.erste_runde_beste} von {n} Plänen ist Runde 1 am besten"
    ab_drei = sum(d.zweite_je_k[3:])
    return [
        ["Er ist immer zu sehen: Reicht überhaupt ein Jäger?", "Auf Rundwege achten",
         "Ohne Rundweg fängt ein Jäger; kommt eine Strecke dazu, die einen Rundweg aus mindestens vier Stationen schließt, kann er den Fang nicht mehr erzwingen",
         "Netz ohne Rundweg bzw. mit dieser einen Strecke mehr, nicht beliebige Netze mit Rundwegen; Stehen erlaubt; der Jäger wählt seine Station zuerst",
         "„Ein Jäger reicht nicht immer“"],
        ["Er ist immer zu sehen, ein Jäger","Prüfen, ob sich das Netz Station für Station abbauen lässt; sonst kann ein Jäger den Fang nicht erzwingen",
         f"Auf allen {zahl(C.ABBAU_NETZE)} zusammenhängenden Netzen bis {C.ABBAU_STATIONEN} Stationen geben Abbauprobe und Rückwärtsrechnung dieselbe Antwort",
         "Netz zusammenhängend; Stehen erlaubt; der Jäger wählt seine Station zuerst", "„Vom Fang aus rückwärts“"],
        ["Er ist immer zu sehen, mehrere Jäger", "Rückwärts rechnen und die Zahl der Jäger erhöhen",
         f"Dodekaeder-Plan ({C.DODEKAEDER_STATIONEN} Stationen): Zwei Jäger reichen nicht, drei schon; ist eine beliebige Strecke gesperrt, reichen zwei",
         "Netze bis 20 Stationen; Stehen erlaubt", "„Mehrere Jäger“"],
        ["Er ist nie zu sehen", "Das Netz räumen, notfalls mit mehr Jägern",
         f"Auf {C.SICHT_MEHR} von {C.SICHT_NETZE} zusammenhängenden Netzen mit 2 bis {C.SICHT_STATIONEN} Stationen braucht es ohne Sicht mehr Jäger als mit Sicht",
         "sicherer Fang; Stehen erlaubt; jedes Netz einmal gezählt", "„Das Netz räumen“"],
        ["Er ist nie zu sehen, und ein Jäger hat auf zwei Sternen und einem Binärbaum keinen festen Plan", "Dort die Züge würfeln",
         f"Stern mit drei Zweigen der Länge 2 (7 Stationen): jede Runde auf eine gewürfelte Nachbarstation, nur nie sofort zurück (außer am Ende eines Zweigs), "
         f"ab der Mitte im Mittel nach höchstens {wuerfel} Runden (blind gewürfelt, Stehen eingeschlossen: {C.WUERFEL_BLIND})",
         "gerechnet nur auf diesen drei Bäumen (7, 10 und 15 Stationen); er sieht den Jäger und kennt die Würfelregel, aber nicht die künftigen Würfe; nur ein Mittelwert, "
         f"keine Frist. Kann ein Jäger ihn nicht einmal bei ständiger Sicht sicher fangen (auf {ohne_einen} der {n} Stadtpläne), hilft ihm Würfeln nicht",
         "„Würfeln hilft“"],
        ["Sein Standort wird alle k Züge gemeldet", "Mit dem Ortungsabstand rechnen; vor allem die erste Meldung zählt",
         f"Wo vor dem Fang eine zweite Meldung möglich ist, ändern die weiteren Meldungen die Fangzeit in {d.zweite_gleich} von {d.zweite_faelle} Fällen "
         f"(Stadtplan und k = 1 bis 8) nicht; ab k = 4 kommt es auf {'keinem Plan' if ab_drei == 0 else f'{ab_drei} Fällen'} zu einer zweiten",
         f"12 Stationen, zwei Jäger, {n} Pläne", "„Ortung alle k Züge“"],
        ["Er ist nie zu sehen, aber jede Fahrt verrät das Verkehrsmittel", "Die Fahrkarte mitrechnen",
         f"Ein Jäger fängt mit ihr auf {karte_ein} von {n} Plänen sicher, ohne sie auf {nie_ein}",
         "Stadtpläne mit 12 Stationen; drei Verkehrsmittel, der Bus auf etwa der Hälfte der Strecken; er muss jede Runde ziehen (darf er stehen und dabei eine beliebige Karte zeigen, half sie auf keinem Plan)",
         "„Die Fahrkarte verrät“"],
        ["Eine einzige Ortung, Zeitpunkt frei wählbar", "Gleich in der ersten Runde orten", erste,
         "12 Stationen, zwei Jäger, ihre Startstationen frei gewählt; gemessen, nicht bewiesen", "„Ortung alle k Züge“"],
    ]


NICHT_GEMESSEN = (
    "Sicht nur bis zu einem bestimmten Abstand",
    "mehrere Flüchtige",
    "Ausgänge, über die er entkommen kann",
    "Würfeln zusammen mit Ortung",
    "die Stufen dieser Seite auf anderen Netzfamilien als diesen Gitterplänen (in dieser Demo; Einzelwerte mit Diagonalen stehen in „Die Fahrkarte verrät“)",
)


def strecken_spanne():
    """(kleinste, größte) Zahl der Strecken unter den 200 Stadtplänen."""
    zahlen = [len(S.netz_fuer(seed)[1]) for seed in range(1, C.PLAN_SEEDS_BIS + 1)]
    return min(zahlen), max(zahlen)
