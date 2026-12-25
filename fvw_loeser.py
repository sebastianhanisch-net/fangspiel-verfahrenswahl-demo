"""Die garantierte Fangzeit je Informationsstufe: was die Jäger erfahren, entscheidet, wie viele Runden sie im schlimmsten Fall brauchen.

Regeln: c Jäger und ein Flüchtiger stehen auf Stationen. Je Runde ziehen erst die Jäger (jeder höchstens eine Strecke, Stehen erlaubt), dann der Flüchtige (höchstens
eine Strecke, nie auf einen Jäger). Zieht ein Jäger auf den Flüchtigen, ist er gefangen. Die Jäger sollen ihn SICHER fangen: Er darf ihren Plan kennen.

Zwei Spiele, die nie gemischt werden:
  * Regel A (zwang=False): der Flüchtige darf stehen bleiben.
  * Regel B (zwang=True): er muss ziehen; kann er nicht, ist er gefangen.
Mit `karte=True` erfahren die Jäger bei jedem seiner Züge das Verkehrsmittel der benutzten Strecke, nicht die Zielstation.

Wissen der Jäger = Menge der möglichen Standorte als Bitmaske. v[C][S] = Runden, die die Jäger von der Stellung C aus höchstens noch brauchen, wenn S die möglichen
Standorte sind. Gerechnet wird rückwärts, nur mit ganzen Zahlen; NIE heißt „nicht zu erzwingen“."""

from itertools import combinations_with_replacement, product

import numpy as np

from fvw_netz import nachbarmasken

NIE = 250      # Werte in uint8; alle Fangzeiten liegen weit darunter


class Spiel:
    def __init__(self, netz, jaeger=2, *, zwang=False, karte=False):
        n = netz[0]
        self.netz, self.n, self.jaeger, self.zwang, self.karte = netz, n, jaeger, zwang, karte
        self.voll = 1 << n
        self.stellungen = list(combinations_with_replacement(range(n), jaeger))
        nummer = {s: i for i, s in enumerate(self.stellungen)}
        nah = nachbarmasken(netz)
        nachbarn = [[v for v in range(n) if nah[u] >> v & 1] for u in range(n)]
        self.zuege = [sorted({nummer[tuple(sorted(w))] for w in product(*(nachbarn[u] for u in s))}) for s in self.stellungen]
        self.frei = [(self.voll - 1) & ~sum({1 << v for v in s}) for s in self.stellungen]
        # Fluchtzüge: je Meldung (ohne Karte nur eine, mit Karte je Verkehrsmittel) die Nachbarmasken, offen bei Zugzwang
        arten = sorted({a for _, _, a in netz[1]}) if karte else [None]
        masken = [nachbarmasken(netz, offen=zwang, art=a) for a in arten]
        menge = np.arange(self.voll, dtype=np.int64)
        frei = np.array(self.frei, dtype=np.int64)
        self.nach = []                                        # je Meldung: [C'][S] -> mögliche Standorte nach Jägerzug C' und Fluchtzug
        for maske in masken:
            ausbreitung = np.zeros(self.voll, dtype=np.int64)
            for v in range(n):
                ausbreitung[1 << v:1 << (v + 1)] = ausbreitung[: 1 << v] | maske[v]
            self.nach.append(ausbreitung[menge[None, :] & frei[:, None]] & frei[:, None])
        self._zeile = np.arange(len(self.stellungen))[:, None]
        self._nie = None

    # --- Bausteine ---------------------------------------------------------------------------------------------------------------------------

    def _leer(self):
        v = np.full((len(self.stellungen), self.voll), NIE, dtype=np.uint8)
        v[:, 0] = 0
        return v

    def _schlimmste_meldung(self, v):
        """q[C][S] = größter Wert v[C][{x}] über x in S: was eine Ortung im schlimmsten Fall bringt."""
        q = np.zeros_like(v)
        for x in range(self.n):
            q[:, 1 << x:1 << (x + 1)] = np.maximum(q[:, : 1 << x], v[:, 1 << x][:, None])
        return q

    def _runde(self, v, ortung):
        """Eine Runde rückwärts: v = Werte ab der nächsten Runde, ortung = wird nach dem Fluchtzug dieser Runde geortet?"""
        q = self._schlimmste_meldung(v) if ortung else v
        wert = q[self._zeile, self.nach[0]]
        for nach in self.nach[1:]:                            # der Flüchtige wählt das Verkehrsmittel, das den Jägern am meisten Zeit kostet
            wert = np.maximum(wert, q[self._zeile, nach])
        wert = np.minimum(wert.astype(np.int16) + 1, NIE).astype(np.uint8)
        neu = np.empty_like(wert)
        for i, ziele in enumerate(self.zuege):
            neu[i] = wert[ziele].min(axis=0)
        neu[:, 0] = 0
        return neu

    def _start(self, v):
        """Kleinste Rundenzahl vom Start weg: die Jäger wählen ihre Stationen, der Start des Flüchtigen ist unbekannt. None: nie sicher."""
        t = min(int(v[i, self.frei[i]]) for i in range(len(self.stellungen)))
        return None if t >= NIE else t

    def _nie_feld(self):
        if self._nie is None:
            v = self._leer()
            while True:
                neu = self._runde(v, False)
                if np.array_equal(neu, v):
                    break
                v = neu
            self._nie = v
        return self._nie

    # --- Stufen ------------------------------------------------------------------------------------------------------------------------------

    def ohne_ortung(self):
        return self._start(self._nie_feld())

    def ortungsrunden(self, runden):
        """Garantierte Fangzeit, wenn genau in den Runden `runden` geortet wird (nach dem Fluchtzug) und sonst nie."""
        v = self._nie_feld()
        for t in range(max(runden, default=0), 0, -1):
            v = self._runde(v, t in runden)
        return self._start(v)

    def einmal(self, r):
        """Genau eine Ortung, in Runde r."""
        return self.ortungsrunden({r})

    def takt(self, k):
        """Ortung in den Runden k, 2k, 3k, ...; None: nie sicher. Ist der Fang schon ohne Ortung sicher, enden spätestens dann alle Jagden, spätere Ortungen
        ändern nichts, und die endlich vielen Ortungen reichen. Sonst wird der periodische Fixpunkt gerechnet (eine Werteebene je Phase)."""
        nie = self.ohne_ortung()
        if nie is not None:
            return self.ortungsrunden(set(range(k, nie + 1, k)))
        phasen = [self._leer() for _ in range(k)]
        geaendert = True
        while geaendert:
            geaendert = False
            for p in range(k - 1, -1, -1):
                neu = self._runde(phasen[(p + 1) % k], p == k - 1)
                geaendert |= not np.array_equal(neu, phasen[p])
                phasen[p] = neu
        return self._start(phasen[0])

    def sicht(self):
        """Ständige Sicht: Die Jäger stellen sich auf, der Flüchtige wählt seinen Start sichtbar, danach wird jeder seiner Züge gemeldet.

        Das ist nicht Ortung nach jedem Zug: Dort ist der erste Jägerzug blind."""
        n = self.n
        wege = nachbarmasken(self.netz, offen=self.zwang)
        offen = np.array([[bool(self.frei[i] >> x & 1) for x in range(n)] for i in range(len(self.stellungen))])
        nachbar = np.array([[bool(wege[x] >> y & 1) for y in range(n)] for x in range(n)])
        t = np.full((len(self.stellungen), n), NIE, dtype=np.uint8)
        while True:
            nach_jaegerzug = np.empty_like(t)                  # [C'][x]: Restrunden, wenn die Jäger jetzt nach C' ziehen
            for i in range(len(self.stellungen)):
                groesste = np.where(nachbar & offen[i][None, :], t[i][None, :], 0).max(axis=1)     # ohne Zugmöglichkeit: 0 (gefangen)
                nach_jaegerzug[i] = np.where(offen[i], np.minimum(groesste.astype(np.int16) + 1, NIE), 1)
            neu = np.empty_like(t)
            for i, ziele in enumerate(self.zuege):
                neu[i] = nach_jaegerzug[ziele].min(axis=0)
            if np.array_equal(neu, t):
                break
            t = neu
        start = int(np.where(offen, t, 0).max(axis=1).min())
        return None if start >= NIE else start
