"""Orakel für jede Stufe: eine Vorwärtssuche mit Rundenzähler in reinem Python über Mengen möglicher Stationen (frozenset), ohne Bitmasken, ohne numpy und ohne
die Rückwärtsrechnung der Demo. Gefragt wird jeweils: Können die Jäger den Fang in höchstens T Runden erzwingen? Die Fangzeit ist das kleinste solche T.

Bei „einmal“ wählen die Jäger im Orakel selbst, in welcher Runde sie orten (auch abhängig vom Verlauf); die Demo nimmt das beste feste r."""

import itertools
import random
from functools import lru_cache

import pytest

import fvw_netz as N
from fvw_loeser import Spiel
from fvw_studie import netz_fuer

GRENZE = 40         # Runden; wird sie erreicht, gilt der Fang als nicht zu erzwingen (auf Netzen dieser Größe reicht das weit)


class Orakel:
    def __init__(self, netz, jaeger, zwang=False, karte=False):
        n, strecken = netz
        self.n = n
        arten = sorted({a for _, _, a in strecken}) if karte else [None]
        self.wege = []                                                   # je Meldung: Station -> Menge der Fluchtziele
        for art in arten:
            ziele = {v: set() if zwang else {v} for v in range(n)}
            for u, v, a in strecken:
                if art is None or a == art:
                    ziele[u].add(v)
                    ziele[v].add(u)
            self.wege.append({v: frozenset(z) for v, z in ziele.items()})
        nah = {v: {v} for v in range(n)}
        for u, v, _ in strecken:
            nah[u].add(v)
            nah[v].add(u)
        self.nah = nah
        self.stellungen = list(itertools.combinations_with_replacement(range(n), jaeger))
        self.zuege = {c: sorted({tuple(sorted(w)) for w in itertools.product(*(sorted(nah[u]) for u in c))}) for c in self.stellungen}

    def nachher(self, c2, menge, wege):
        besetzt = set(c2)
        ziel = set()
        for x in menge - besetzt:
            ziel |= wege[x]
        return frozenset(ziel - besetzt)

    def fangzeit(self, art, k=None):
        """art: 'nie', 'takt' (mit k) oder 'einmal' (eine Ortung, Runde frei)."""
        alle = frozenset(range(self.n))

        @lru_cache(maxsize=None)
        def gewinnt(c, menge, phase, budget, rest):
            if not menge:
                return True
            if rest == 0:
                return False
            for c2 in self.zuege[c]:
                neu = [self.nachher(c2, menge, wege) for wege in self.wege]
                if art == "takt" and phase == k - 1:
                    if all(gewinnt(c2, frozenset([x]), 0, budget, rest - 1) for s in neu for x in s):
                        return True
                    continue
                folgephase = (phase + 1) % k if art == "takt" else 0
                if all(gewinnt(c2, s, folgephase, budget, rest - 1) for s in neu):
                    return True
                if art == "einmal" and budget and all(gewinnt(c2, frozenset([x]), 0, budget - 1, rest - 1) for s in neu for x in s):
                    return True
            return False

        for t in range(1, GRENZE + 1):
            if any(gewinnt(c, alle - set(c), 0, 1, t) for c in self.stellungen):
                return t
        return None

    def sicht(self):
        @lru_cache(maxsize=None)
        def gewinnt(c, x, rest):
            if rest == 0:
                return False
            for c2 in self.zuege[c]:
                if x in c2 or all(gewinnt(c2, y, rest - 1) for y in self.wege[0][x] - set(c2)):
                    return True
            return False

        for t in range(1, GRENZE + 1):
            if any(all(gewinnt(c, x, t) for x in range(self.n) if x not in c) for c in self.stellungen):
                return t
        return None


def zufallsplan(zufall, n):
    """Zusammenhängendes Zufallsnetz: Zufallsbaum plus einige weitere Strecken, jede mit einer Art 0 bis 2."""
    paare = [(zufall.randrange(i), i) for i in range(1, n)]
    for u in range(n):
        for v in range(u + 1, n):
            if (u, v) not in paare and zufall.random() < 0.15:
                paare.append((u, v))
    return n, sorted((u, v, zufall.randrange(3)) for u, v in paare)


def vergleiche(netz, jaeger):
    """Alle Stufen beider Regeln auf einem Netz; liefert die Liste der Abweichungen und die Zahl der Vergleiche."""
    fehler, anzahl = [], 0

    def pruefe(name, ist, soll):
        nonlocal anzahl
        anzahl += 1
        if ist != soll:
            fehler.append((name, ist, soll, netz, jaeger))

    for zwang in (False, True):
        o, s = Orakel(netz, jaeger, zwang=zwang), Spiel(netz, jaeger, zwang=zwang)
        pruefe(("nie", zwang), s.ohne_ortung(), o.fangzeit("nie"))
        for k in (1, 2, 4):
            pruefe(("takt", k, zwang), s.takt(k), o.fangzeit("takt", k))
        pruefe(("sicht", zwang), s.sicht(), o.sicht())
        if not zwang:
            einzel = [t for t in (s.einmal(r) for r in range(1, 9)) if t is not None]
            soll = o.fangzeit("einmal")
            if soll is None or soll <= 8:                              # feste Runden bis 8 decken alle Fälle bis Fangzeit 8 ab
                pruefe("einmal", min(einzel) if einzel else None, soll)
    pruefe("karte", Spiel(netz, jaeger, zwang=True, karte=True).ohne_ortung(), Orakel(netz, jaeger, zwang=True, karte=True).fangzeit("nie"))
    return fehler, anzahl


@pytest.mark.parametrize("seed", range(40))
def test_random_six_station_nets_every_step(seed):
    zufall = random.Random(seed)
    fehler, anzahl = vergleiche(zufallsplan(zufall, 6), 1 + seed % 2)
    assert anzahl >= 11 and not fehler, fehler


def test_example_plan_against_the_forward_search():
    """Der Beispielplan mit 12 Stationen und zwei Jägern, jede Stufe."""
    netz = netz_fuer(37)
    o = Orakel(netz, 2)
    assert (o.fangzeit("nie"), o.fangzeit("takt", 4), o.fangzeit("takt", 2), o.fangzeit("einmal"), o.fangzeit("takt", 1), o.sicht()) == (7, 5, 5, 4, 4, 3)
    karte = N.drei_verkehrsmittel(netz, 37)
    oz = Orakel(netz, 2, zwang=True)
    assert (oz.fangzeit("nie"), Orakel(karte, 2, zwang=True, karte=True).fangzeit("nie"), oz.fangzeit("takt", 1), oz.sicht()) == (6, 4, 3, 2)
    assert Orakel(karte, 1, zwang=True, karte=True).fangzeit("nie") == 9
