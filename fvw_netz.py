"""Netze: Stadtpläne aus Stationen und Strecken, jede Strecke mit einem Verkehrsmittel. Nur Standardbibliothek und der eigene Zufallsgenerator.

Ein Netz ist (n, strecken) mit strecken = sortierte Liste von (u, v, art), u < v; die Stationen heißen 0 bis n-1, `art` ist die Nummer des Verkehrsmittels.
Alle Ergebnisse sind Listen oder Tupel in fester Reihenfolge (nie Reihenfolgen aus set oder dict)."""

from fvw_rng import SplitMix64

# Zufalls-Seed der Verkehrsmittel = MISCHUNG + Zufalls-Seed des Plans (eigener Strom neben dem Stadtplan)
MISCHUNG = 70000


def netz_aus(n, paare, art=0):
    """Netz aus Stationenpaaren; die Paare werden geordnet und sortiert, alle mit derselben Art."""
    return n, sorted((min(u, v), max(u, v), art) for u, v in paare)


def pfad(n):
    return netz_aus(n, [(i, i + 1) for i in range(n - 1)])


def gitter(zeilen, spalten):
    paare = []
    for z in range(zeilen):
        for s in range(spalten):
            v = z * spalten + s
            if s + 1 < spalten:
                paare.append((v, v + 1))
            if z + 1 < zeilen:
                paare.append((v, v + spalten))
    return netz_aus(zeilen * spalten, paare)


def stadt(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Zufälliger Stadtplan auf dem Gitter: die Gitterstrecken werden gemischt (Fisher-Yates); eine Strecke, die zwei noch getrennte Teile verbindet, gehört dazu,
    jede andere mit Wahrscheinlichkeit p_extra. Jede Strecke bekommt eine von `arten` Arten."""
    zufall = SplitMix64(seed)
    n, alle = gitter(zeilen, spalten)
    rest = list(alle)
    for i in range(len(rest) - 1, 0, -1):
        j = zufall.below(i + 1)
        rest[i], rest[j] = rest[j], rest[i]
    wurzel = list(range(n))

    def finde(x):
        while wurzel[x] != x:
            wurzel[x] = wurzel[wurzel[x]]
            x = wurzel[x]
        return x

    strecken = []
    for u, v, _ in rest:
        a, b = finde(u), finde(v)
        nimm = a != b
        if nimm:
            wurzel[a] = b
        else:
            nimm = zufall.uniform() < p_extra
        if nimm:
            strecken.append((u, v, zufall.below(arten)))
    return n, sorted(strecken)


def drei_verkehrsmittel(netz, seed):
    """Die Verteilung der Demo „Die Fahrkarte verrät“ bei drei Verkehrsmitteln: die Strecken werden gemischt (eigener Zufallsstrom) und in vier möglichst
    gleich große Viertel geteilt; die ersten zwei Viertel bekommen die Art 0, das dritte die Art 1, das vierte die Art 2."""
    n, strecken = netz
    m = len(strecken)
    viertel = [m // 4 + (i < m % 4) for i in range(4)]
    zufall = SplitMix64(MISCHUNG + seed)
    reihe = list(range(m))
    for i in range(m - 1, 0, -1):
        j = zufall.below(i + 1)
        reihe[i], reihe[j] = reihe[j], reihe[i]
    art = [a for a, anzahl in zip((0, 0, 1, 2), viertel) for _ in range(anzahl)]
    neu = [None] * m
    for platz, strecke in enumerate(reihe):
        neu[strecke] = art[platz]
    return n, [(u, v, neu[i]) for i, (u, v, _) in enumerate(strecken)]


def gitter_positionen(zeilen, spalten):
    """Koordinaten fürs Bild, Zeile 0 oben. Nur zum Zeichnen: nichts rechnet damit."""
    return [(s, -z) for z in range(zeilen) for s in range(spalten)]


def nachbarmasken(netz, offen=False, art=None):
    """Bitmaske der Nachbarn je Station; abgeschlossen (mit der Station selbst), wenn offen=False; mit `art` nur die Strecken dieser Art."""
    n, strecken = netz
    masken = [0 if offen else 1 << v for v in range(n)]
    for u, v, a in strecken:
        if art is None or a == art:
            masken[u] |= 1 << v
            masken[v] |= 1 << u
    return masken
