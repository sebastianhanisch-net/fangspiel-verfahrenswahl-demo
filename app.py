"""Was ist es wert, ihn zu sehen? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Zwei Jäger suchen einen Flüchtigen auf einem Stadtplan und wollen ihn sicher fangen. Die Seite stellt nebeneinander, wie viele Runden das dauert, je nachdem, was
die Jäger über seinen Standort erfahren, und gibt einen Wegweiser über die Lagen der Demo-Reihe. Alle Zahlen sind vorgerechnet (fvw_zahlen.json).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pandas  # noqa: F401  früh geladen, damit kein Lauf beim Kaltstart ein halb geladenes Modul sieht
import streamlit as st

import fvw_constants as C
import fvw_evaluation as ev
from fvw_layout import dunkles_design, kopf_css
from fvw_netz import gitter_positionen
from fvw_pdf_export import bericht
from fvw_plot import balken, stadtplan
from fvw_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from fvw_studie import netz_fuer

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Was ist es wert, ihn zu sehen? – Sebastian Hanisch", layout="wide")

# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in fvw_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Was ist es wert, ihn zu sehen?")

st.markdown(
    """
Fahndung in einer erfundenen Stadt: Zwei **Jäger** suchen einen **Flüchtigen** auf einem **Stadtplan** aus Stationen und Strecken und wollen ihn **sicher** fangen, auch wenn er ihren Plan kennt.
Diese Seite stellt nebeneinander, wie viele Runden das dauert, je nachdem, was die Jäger über seinen Standort erfahren (**Ortung**), und gibt einen **Wegweiser**, was man in welcher Lage nimmt.
Weiter unten folgen **Wo die Annahmen enden** und die **Mathematische Formulierung**. Fachname des Spiels: *Cops and Robbers*, ohne jede Sicht *Zero-Visibility Cops and Robbers*.
"""
)

with st.expander("So funktioniert der Vergleich", expanded=True):
    st.markdown(
        """
1. **Stadtpläne:** 200 Pläne mit 12 Stationen auf einem Raster von 3 mal 4, zwei Jäger. Sie wählen ihre Stationen, ohne den Start des Flüchtigen zu kennen (außer bei ständiger Sicht).
2. **Runde:** Erst ziehen die Jäger, dann der Flüchtige, jeder höchstens eine Strecke. Er geht nie auf einen Jäger und ist gefangen, wenn ein Jäger auf seine Station zieht.
3. **Fangzeit:** die kleinste Rundenzahl, in der die Jäger den Fang gegen jeden Fluchtweg erzwingen.
4. **Was die Jäger erfahren:** nichts; seinen Standort alle k Züge (Ortung nach seinem Zug in den Runden k, 2k, 3k, …); seinen Standort ein einziges Mal; seinen Standort nach jedem Zug
(der erste Jägerzug ist trotzdem blind); oder ständige Sicht (auch der Start ist bekannt).
5. **Zwei Spiele:** Oben darf er stehen bleiben (Regel A). Darunter, getrennt, muss er ziehen (Regel B); dort gibt es die Stufe „nur das Verkehrsmittel“.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um die Ansicht zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, der aktive ist hervorgehoben
    st.header("⚙️ Einstellungen")
    ansicht = st.radio("Ansicht", options=list(C.ANSICHT_NAMEN), format_func=C.ANSICHT_NAMEN.get, key="ansicht_radio",
                       help="Mittel und Spanne über die 200 Stadtpläne oder die Fangzeiten eines einzelnen Plans.")

sync_query_params({"ansicht_radio": ansicht})

a = ev.stufen_a()
b = ev.stufen_b()
mittel = ansicht == C.ANSICHT_MITTEL
wert_a = {k: (ev.zahl(s.mittel) if mittel else str(s.beispiel)) for k, s in a.items()}

# --- Die Stufen -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Die Stufen")


def _abstand(stufe):
    """Delta „mein Wert minus ohne Ortung“ in Runden."""
    if mittel:
        return f"{ev.zahl(stufe.mittel - a['nie'].mittel)} Runden"
    return f"{stufe.beispiel - a['nie'].beispiel} Runden"


m1, m2, m3 = st.columns(3)
m1.metric("Ohne Ortung", wert_a["nie"])
m2.metric("Eine einzige Ortung", wert_a["einmal"], delta=_abstand(a["einmal"]), delta_color="inverse")
m3.metric("Ortung nach jedem Zug", wert_a["jeder"], delta=_abstand(a["jeder"]), delta_color="inverse")

st.markdown(f"**Er darf stehen bleiben** ({'Mittel über 200 Stadtpläne' if mittel else 'Beispielplan 37'})")
hervor = (a["einmal"].name,)
st.plotly_chart(balken(ev.balken(a, ansicht), hervor=hervor), width="stretch", key="balken_a", config={"displayModeBar": False})
st.caption("Kürzer ist besser. Schraffiert: eine einzige Ortung. " + ("In Klammern die Spanne über die 200 Pläne." if mittel else "Ein einzelner Plan, keine Mittelwerte."))

kopf_a, zeilen_a = ev.tabelle(a, ansicht)
kopf_b, zeilen_b = ev.tabelle(b, ansicht)
art, kern_text = ev.verdict_kern(ansicht)
saetze_a = [ev.satz_einmal_gegen_alle2(), ev.satz_einmal_gegen_jeder()]
netz = netz_fuer(C.BEISPIEL_SEED)
positionen = gitter_positionen(C.ZEILEN, C.SPALTEN)

# PDF unter dem Hauptbild, erzeugt erst auf Klick
if st.button("📄 PDF erstellen", key="pdf_knopf"):
    daten = bericht(
        "Was ist es wert, ihn zu sehen?",
        zeilen=[("Ansicht", C.ANSICHT_NAMEN[ansicht]), ("Ohne Ortung (Runden)", wert_a["nie"]), ("Eine einzige Ortung (Runden)", wert_a["einmal"]),
                ("Ortung nach jedem Zug (Runden)", wert_a["jeder"])],
        plan=None if mittel else dict(netz=netz, positionen=positionen),
        legende="" if mittel else "Der Beispielplan (Zufalls-Seed 37); die Zahlen sind die Nummern der Stationen.",
        verdikte=[kern_text, *saetze_a, ev.satz_fahrkarte()],
        tabellen=[("Er darf stehen bleiben", kopf_a, zeilen_a), ("Er muss ziehen", kopf_b, zeilen_b), ("Wegweiser", ev.WEGWEISER_KOPF, ev.wegweiser())],
        fussnote="Demo von Sebastian Hanisch, sebastianhanisch.net. Sicherer Fang auf erfundenen Stadtplänen.",
    )
    st.session_state["pdf"] = (daten, ansicht)
if st.session_state.get("pdf", (None, None))[1] == ansicht:
    st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="was-ist-es-wert-ihn-zu-sehen.pdf", mime="application/pdf", key="pdf_laden")

st.table([dict(zip(kopf_a, zeile)) for zeile in zeilen_a])
st.markdown(("" if mittel else "Über alle 200 Stadtpläne: ") + saetze_a[0])
st.markdown(saetze_a[1])

if not mittel:
    st.markdown(f"**Der Beispielplan** (Zufalls-Seed {C.BEISPIEL_SEED}, {len(netz[1])} Strecken)")
    st.plotly_chart(stadtplan(netz, positionen), width="stretch", key="stadtplan", config={"displayModeBar": False})
    st.caption("Kreise mit Nummern: Stationen. Linien: Strecken.")

# --- Regel B --------------------------------------------------------------------------------------------------------------------------------

st.markdown("### Hier muss er ziehen")
st.markdown("Das ist ein anderes Spiel: Der Flüchtige darf nicht stehen bleiben, und wer nicht ziehen kann, ist gefangen. Die Zahlen lassen sich nicht mit denen oben vergleichen.")
st.plotly_chart(balken(ev.balken(b, ansicht), hervor=(b["karte"].name,)), width="stretch", key="balken_b", config={"displayModeBar": False})
st.caption("Schraffiert: nur die Fahrkarte, also das Verkehrsmittel je Zug (drei Verkehrsmittel).")
st.table([dict(zip(kopf_b, zeile)) for zeile in zeilen_b])
st.markdown(("" if mittel else "Über alle 200 Stadtpläne: ") + ev.satz_fahrkarte())

# --- Kernfrage ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Was ist eine Ortung wert?")
getattr(st, art)(kern_text)

# --- Wegweiser ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🧭 Wegweiser: Was nimmt man in welcher Lage?")
st.table([dict(zip(ev.WEGWEISER_KOPF, zeile)) for zeile in ev.wegweiser()])
st.caption(
    "Jede Zeile nennt die Demo der Reihe, in der Rechnung und Voraussetzungen stehen.Die Zahlen zu Ortung und Fahrkarte folgen aus der vorgerechneten "
    "Zahlendatei dieser Demo, ausgenommen der Satz zur beliebigen Karte."
)
st.markdown("**Nicht gemessen, darum ohne Rat:** " + "; ".join(ev.NICHT_GEMESSEN) + ".")

st.markdown("---")

# --- Grenzen --------------------------------------------------------------------------------------------------------------------------------

details = ev.ortungsdetails()
st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    f"""
| Annahme | Wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| **Zwei Jäger auf Gitterplänen mit 12 Stationen.** | Auf anderen Netzen kann das Wissen auch die Zahl der Jäger ändern: Auf dem Stern mit drei Zweigen der Länge 2 reicht mit ständiger Sicht einer, ohne Sicht braucht es zwei. Auf den 16-Stationen-Plänen aus den Zufalls-Seeds 9, 15 und 16 reichen mit Sicht zwei, ohne jede Ortung braucht es drei. | „Das Netz räumen“, „Ortung alle k Züge“ |
| **Ein Mittelwert über Pläne.** | Für einen einzelnen Plan ist er keine Zusage; darum stehen Spanne und Beispielplan daneben. | – |
| **Häufiger orten ist nie schlechter.** | Sicher ist das nur, wenn die Ortungen der einen Stufe in der anderen enthalten sind (etwa alle 2 gegen alle 4 Züge). Auf {details.seltener_schneller} von {a['nie'].plaene} Plänen ist ein größerer Abstand schneller, um höchstens {ev.runden(details.seltener_ersparnis)}. | „Ortung alle k Züge“ |
| **Er darf stehen (oben) oder muss ziehen (unten).** | Das sind zwei Spiele mit eigenen Zahlen. | „Die Fahrkarte verrät“ |
| **Sicherer Fang.** | Ein zufällig laufender Flüchtiger ist eine andere Frage; dazu ist hier nichts gemessen. | – |
"""
)

st.markdown("---")

with st.expander("🔍 Wie gemessen"):
    kleinste, groesste = ev.strecken_spanne()
    st.markdown(
        f"""
* **Stadtpläne:** Zufalls-Seeds 1 bis {C.PLAN_SEEDS_BIS}, Raster 3 mal 4, ein Spannbaum des Gitters und jede weitere Gitterstrecke mit Wahrscheinlichkeit 0,45; {kleinste} bis {groesste} Strecken je Plan.
* **Rechnung:** rückwärts über alle Stellungen der Jäger und alle Mengen möglicher Stationen des Flüchtigen, nur mit ganzen Zahlen. Ausgegeben werden Rundenzahlen, keine Züge; Gleichstände zwischen
Zügen ändern deshalb nichts.
* **Vorgerechnet:** `tools/fvw_messung.py` erzeugt `fvw_zahlen.json`; diese Seite liest die Datei und rechnet nichts.
* **Fahrkarte:** drei Verkehrsmittel, je Plan zufällig auf die Strecken verteilt; das erste (im Bild der Demo „Die Fahrkarte verrät“ der Bus) auf etwa der Hälfte.
* **Gegenprobe:** Ein Test rechnet jede Stufe auf kleinen Zufallsnetzen noch einmal als Vorwärtssuche in reinem Python.
* **Im Kleinen:** Auf einem Weg mit 9 Stationen, ein Jäger, dauert der sichere Fang mit bekanntem Start 4 Runden, mit Ortung nach jedem Zug 5, mit einer einzigen Ortung 5, alle 2 Züge 6, alle 4 Züge 8
und ohne Ortung 8. Die Enden sind von Hand zu sehen: Mit bekanntem Start stellt sich der Jäger in die Mitte, der Flüchtige läuft zu einem Ende, 4 Strecken weit. Ohne Ortung läuft der Jäger von einem
Ende zum anderen, 8 Strecken.
"""
    )

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind der Stadtplan, die Zahl der Jäger und was sie erfahren; gesucht ist die kleinste Rundenzahl, in der sie den Fang sicher erzwingen.

| Symbol | Bedeutung |
|---|---|
| $N[v]$ | die Station $v$ und alle Stationen, die eine Strecke mit ihr verbindet |
| $C$, $C'$ | Stationen der Jäger vor und nach ihrem Zug (jeder Jäger höchstens eine Strecke) |
| $S$ | Menge der Stationen, an denen der Flüchtige sein kann |
| $V(C, S)$ | Runden, die die Jäger höchstens noch brauchen |

**Eine Runde ohne Ortung.** Nach dem Jägerzug kann der Flüchtige in $S' = N[S \setminus C'] \setminus C'$ sein. Damit ist $V(C, \emptyset) = 0$ und

$$V(C, S) = 1 + \min_{C'} V(C', S').$$

**Eine Runde mit Ortung** (sein Standort $x$ wird nach seinem Zug gemeldet, im schlimmsten Fall der ungünstigste):

$$V(C, S) = 1 + \min_{C'} \max_{x \in S'} V(C', \{x\}), \qquad \max \emptyset = 0.$$

**Fangzeit.** Der Start des Flüchtigen ist unbekannt: $T = \min_C V(C, \text{alle Stationen} \setminus C)$. Bei Ortung alle $k$ Züge wechseln die beiden Runden im Takt. Eine einzige Ortung in Runde $r$
steht nur in Runde $r$; da vorher nichts gemeldet wird, können die Jäger $r$ im Voraus wählen: Gezeigt wird $\min_r$. Bei ständiger Sicht wählt der Flüchtige seinen Start nach den Jägern.

**Er muss ziehen.** $N(v)$ enthält $v$ selbst nicht: $S' = N(S \setminus C') \setminus C'$. Mit Fahrkarte erfahren die Jäger das Verkehrsmittel $m$, also $S'_m = N_m(S \setminus C') \setminus C'$ und
$V(C, S) = 1 + \min_{C'} \max_m V(C', S'_m)$.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html)."
)
