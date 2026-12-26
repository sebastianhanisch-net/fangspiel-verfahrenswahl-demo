# Was ist es wert, ihn zu sehen? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fangspiel-verfahrenswahl-demo.streamlit.app/)**

Demo der Reihe „Fangen und Entkommen“ (Bereich Spieltheorie) auf der Website „Sebastian Hanisch – Operations Research und Machine Learning“. In einer erfundenen Stadt sollen zwei **Jäger** einen
**Flüchtigen** auf einem **Stadtplan** aus Stationen und Strecken **sicher** fangen: auch wenn er ihren Plan kennt. Die Seite stellt nebeneinander, wie viele Runden das dauert, je nachdem, was die Jäger über
seinen Standort erfahren (**Ortung**), und gibt einen **Wegweiser** über die anderen Demos der Reihe. Fachname des Spiels: *Cops and Robbers*, ohne jede Sicht *Zero-Visibility Cops and Robbers*.

## Kernfrage

Was ist eine Ortung wert, und was nimmt man in welcher Lage?

Ohne jede Ortung dauert der sichere Fang im Mittel **6,9** Runden, mit einer einzigen Ortung gleich nach dem ersten Zug des Flüchtigen **3,4**, mit Ortung nach jedem Zug **3,3**.

Voraussetzungen: zwei Jäger; 200 Zufallspläne mit 12 Stationen (Zufalls-Seeds 1 bis 200, 11 bis 17 Strecken); Stehenbleiben erlaubt; sicherer Fang.

## Modell

* Stadtplan auf einem Raster von 3 mal 4 Stationen: ein Spannbaum des Gitters, jede weitere Gitterstrecke mit Wahrscheinlichkeit 0,45. Zwei Jäger.
* Die Jäger wählen ihre Stationen, ohne den Start des Flüchtigen zu kennen (außer bei ständiger Sicht: dort wählt er seinen Start sichtbar nach ihnen). Je Runde ziehen erst die Jäger, dann er, jeder höchstens eine Strecke; er geht nie auf einen Jäger.
* **Regel A** (obere Tabelle): Er darf stehen bleiben. **Regel B** (darunter, getrennt): Er muss ziehen; kann er nicht, ist er gefangen.
* **Ortung alle k Züge:** Meldung nach seinem Zug in den Runden k, 2k, 3k, … **Eine einzige Ortung:** die Jäger wählen die Runde; da vorher nichts gemeldet wird, ist das der beste Einzelwert.
  **Fahrkarte:** je Zug das Verkehrsmittel (drei), nicht die Station; die Verteilung auf die Strecken ist die der Demo „Die Fahrkarte verrät“.

Die Gleichungen stehen im 📐-Expander der App.

## Methodik

* **Rückwärtsrechnung** über alle Stellungen der Jäger und alle Mengen möglicher Stationen (`fvw_loeser.py`), nur ganze Zahlen.
* **Vorgerechnet:** `tools/fvw_messung.py` schreibt `fvw_zahlen.json` (einige Minuten); die App liest die Datei und rechnet nichts.
* **Gegenprobe:** `tests/test_oracle_leiter.py` rechnet jede Stufe als Vorwärtssuche mit Rundenzähler in reinem Python über Mengen (kein numpy), auf Zufallsnetzen mit 6 Stationen und auf dem Beispielplan.
* **Gleiche Zahlen wie in den Nachbar-Demos:** Regel A entspricht der Datei von „Ortung alle k Züge“, Regel B der von „Die Fahrkarte verrät“, Stadtplan für Stadtplan (`tools/nachbarn_pruefen.py`, lokal: 438 Prüfungen, 0 Fehler; in der CI über fest eingetragene Fingerabdrücke in `tests/test_claims.py`).

## Befunde (gemessen, keine Behauptungen)

200 Stadtpläne, zwei Jäger, sicherer Fang.

**Regel A (Stehen erlaubt), Fangzeit in Runden:**

| Was die Jäger erfahren | Mittel | Spanne | Beispielplan 37 |
|---|---|---|---|
| nichts | 6,86 | 5 bis 9 | 7 |
| Standort alle 4 Züge | 5,66 | 5 bis 7 | 5 |
| Standort alle 2 Züge | 4,42 | 4 bis 5 | 5 |
| Standort einmal (am besten gleich nach dem ersten Zug) | 3,43 | 3 bis 5 | 4 |
| Standort nach jedem Zug | 3,31 | 3 bis 4 | 4 |
| ständige Sicht (Start bekannt) | 2,31 | 2 bis 3 | 3 |

**Regel B (er muss ziehen), ein anderes Spiel:**

| Was die Jäger erfahren | Mittel | Spanne | Beispielplan 37 |
|---|---|---|---|
| nichts | 5,20 | 3 bis 8 | 6 |
| je Zug das Verkehrsmittel, nicht den Ort | 3,97 | 3 bis 6 | 4 |
| Standort nach jedem Zug | 2,98 | 2 bis 4 | 3 |
| ständige Sicht (Start bekannt) | 1,98 | 1 bis 3 | 2 |

| Frage | Befund | Test (`tests/test_claims.py`) |
|---|---|---|
| Eine einzige Ortung gegen Ortung nach jedem Zug | Auf 176 von 200 Plänen gleich schnell, auf 24 langsamer, höchstens um 1 Runde. | `test_one_report_against_the_others` |
| Eine einzige Ortung gegen alle 2 Züge | Auf 197 von 200 Plänen schneller, auf 3 gleich, auf keinem langsamer. „Alle 2 Züge“ ist auf 197 Plänen so schnell wie eine einzige Ortung in Runde 2. | `test_one_report_against_the_others` |
| Wann die eine Ortung? | Runde 1 ist auf 200 von 200 Plänen so gut wie jede andere Runde. | `test_round_and_interval_details` |
| Zweite und weitere Meldungen | Wo vor dem Fang eine zweite möglich ist, ändern die weiteren in 259 von 286 Fällen (Plan und k = 1 bis 8) nichts; bei k = 3 gibt es sie auf 3 Plänen, ab k = 4 auf keinem. | `test_round_and_interval_details` |
| Ist häufiger immer besser? | Nur bei verschachtelten Abständen sicher. Auf 8 von 200 Plänen ist ein größerer Abstand um 1 Runde schneller. | `test_round_and_interval_details` |
| Fahrkarte (Regel B) | So viel wert wie der Standort nach jedem Zug auf 33 von 200 Plänen, nichts auf 48. Ein Jäger fängt mit ihr auf 75 von 200 Plänen, ohne sie auf 2 (Bus auf etwa der Hälfte der Strecken). | `test_ticket_counts` |
| Verschachtelte Stufen | Auf keinem Plan ist eine Stufe mit mehr Wissen langsamer als die darin enthaltene. | `test_nesting_never_violated` |

Die Stufen „alle 2“ und „einmal“ sind **nicht** ineinander enthalten: Die Meldung in Runde 1 gehört nicht zu den Meldungen der Runden 2, 4, …

## Wegweiser

Die Seite zeigt je Lage, was man nimmt, mit Befund, Voraussetzung und Titel der Demo. Die Zahlen, die nicht aus der Datei dieser Demo stammen, sind hier **nicht** nachgerechnet, sondern aus den genannten Demos übernommen
(`fvw_constants.py`, lokal gegen deren README geprüft):

| Lage | Übernommener Befund | Aus |
|---|---|---|
| immer zu sehen, reicht ein Jäger? | Netz ohne Rundweg: ja; mit einer Strecke mehr, die einen Rundweg ab vier Stationen schließt: er kann den Fang nicht erzwingen | „Ein Jäger reicht nicht immer“ |
| immer zu sehen, ein Jäger | 12 113 Netze bis 8 Stationen: Abbauprobe und Rückwärtsrechnung gleich | „Vom Fang aus rückwärts“ |
| immer zu sehen, mehrere Jäger | Dodekaeder-Plan: zwei reichen nicht, drei schon; eine gesperrte Strecke: zwei | „Mehrere Jäger“ |
| nie zu sehen | 535 von 995 Netzen mit 2 bis 7 Stationen brauchen ohne Sicht mehr Jäger | „Das Netz räumen“ |
| nie zu sehen, ein Jäger ohne festen Plan (zwei Sterne, ein Binärbaum) | 7er-Stern, nie sofort zurück: im Mittel höchstens 22/3 ≈ 7,33 Runden (blind: 31) | „Würfeln hilft“ |
| Fahrkarte, Stehen erlaubt mit beliebiger Karte | half auf keinem Plan | „Die Fahrkarte verrät“ |

Würfeln wird nur für diese drei Bäume empfohlen. Kann ein Jäger den Flüchtigen nicht einmal bei ständiger Sicht sicher fangen, entkommt ein bestmöglicher Flüchtiger, der den Jäger sieht, auch dem gewürfelten.
Auf den Stadtplänen dieser Demo ist das auf 198 von 200 so: Mit ständiger Sicht fängt ein Jäger nur auf 2 sicher (Zufalls-Seeds 42 und 137; `tests/test_claims.py` rechnet das nach).

Nicht gemessen und darum ohne Rat: Sicht nur bis zu einem bestimmten Abstand, mehrere Flüchtige, Ausgänge, Würfeln zusammen mit Ortung, die Stufen auf anderen Netzfamilien (in dieser Demo; Einzelwerte mit Diagonalen stehen in „Die Fahrkarte verrät“).

## Ehrliche Grenzen

* Die Tabellen gelten für Gitterpläne mit 12 Stationen und zwei Jäger. Auf anderen Netzen kann das Wissen auch die **Zahl** der Jäger ändern (Stern mit drei Zweigen der Länge 2: mit Sicht einer, ohne zwei; 16-Stationen-Pläne aus den Zufalls-Seeds 9, 15, 16: mit Sicht zwei, ohne jede Ortung drei; aus den Demos „Das Netz räumen“ und „Ortung alle k Züge“).
* Ein Mittelwert über Pläne ist keine Zusage für einen Plan; die Spanne steht daneben.
* Regel A und Regel B sind zwei Spiele.
* Sicherer Fang: Ein zufällig handelnder Flüchtiger ist eine andere Frage; dazu ist hier nichts gemessen.
* „Runde 1 ist am besten“ ist gemessen, nicht bewiesen, und gilt bei frei gewählten Startstationen der Jäger.

## Verifikation

151 Tests (`pytest tests`):

* **Kern:** Weg mit 9 Stationen (4, 5, 5, 6, 8, 8 Runden), Beispielplan, Netze und Zufall, mehr Wissen nie langsamer, Umnummerierung, periodischer Fixpunkt gegen die gekürzte Ortungsfolge.
* **Orakel:** `test_oracle_leiter.py` (Vorwärtssuche, siehe Methodik).
* **Zahlen:** `test_claims.py` (Fingerabdrücke der Nachbar-Demos, Tabellen, Wegweiser, App und README) und `test_studie.py` (die ersten 10 Pläne neu gerechnet, Eigenschaften über alle 200).
* **Oberfläche:** AppTest (beide Schnellstarts, beide Ansichten, Permalink, PDF), Layout, Footer, Laufzeit-Importe, Bild und PDF, Neuladen geänderter Module.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `fvw_netz.py` | Stadtplan-Erzeuger, Verkehrsmittel |
| `fvw_rng.py` | SplitMix64 (einzige Zufallsquelle) |
| `fvw_loeser.py` | Rückwärtsrechnung je Informationsstufe |
| `fvw_studie.py` | Kennzahlen eines Stadtplans, Zahlendatei lesen |
| `fvw_zahlen.json` | Vorgerechnete Fangzeiten je Stadtplan |
| `fvw_evaluation.py` | Stufen, Zählungen, Wegweiser, Verdikt, Tabellen |
| `fvw_plot.py` | Balken und Stadtplan-Bild (Plotly, Achsen fest) |
| `fvw_pdf_export.py` | PDF-Bericht (fpdf2) |
| `fvw_presets.py` | Permalink, Schnellstart |
| `fvw_constants.py` | Planmenge, übernommene Werte, Schnellstart-Werte |
| `fvw_layout.py` | Fester Kopf (Stylesheet) |
| `modul_frisch.py` | Geänderte Hilfsmodule nach einem Update neu laden |
| `tools/fvw_messung.py` | Erzeugt und prüft die Zahlendatei |
| `tools/nachbarn_pruefen.py` | Lokaler Abgleich mit den Nachbar-Demos |
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Lauf |
| `.streamlit/config.toml` | Streamlit-Einstellungen |
| `requirements.txt` / `requirements-dev.txt` | Laufzeit / zusätzlich pytest |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Keine eigenen Verläufe und kein neues Verfahren: Zeigen und Erklären ist Sache der anderen Demos der Reihe.
* Kein Regler für Netzgröße oder Jägerzahl; die Zahlen sind vorgerechnet.
* Keine Klicks ins Diagramm.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die Zahlendatei neu erzeugen: `python tools/fvw_messung.py` (mit `--pruefen` nur vergleichen).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html).
