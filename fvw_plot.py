"""Die Bilder: Balken je Informationsstufe und das Stadtplan-Bild (Stationen als nummerierte Kreise, Strecken als Linien, Jäger als blaues Quadrat, Flüchtiger als
oranger Kreis, mögliche Standorte als heller oranger Hof). Farbe ist nie das einzige Merkmal (Form, Strichart, Beschriftung und Legende). Alle Achsen fest, keine
Klicks.

Das Modul kennt kein bestimmtes Netz und hängt nur von plotly ab: Netz = (n, [(u, v, art)]), `positionen` = Liste (x, y) je Station."""

import plotly.graph_objects as go

FARBE_BALKEN = "#4c78a8"
FARBE_BALKEN_HERVOR = "#b5338a"
ACHSE_BIS = 11                # feste Achse in Runden, damit beide Ansichten und beide Spiele im selben Maßstab stehen


def balken(reihen, *, hervor=(), hoehe=None):
    """Waagrechte Balken, einer je Stufe von oben (wenig Wissen) nach unten (viel). reihen = (Name, Länge in Runden, Beschriftung); `hervor` nennt Namen,
    die zusätzlich schraffiert und anders gefärbt sind. Die Zahl steht immer am Balken."""
    namen = [r[0] for r in reihen]
    fig = go.Figure(go.Bar(
        x=[r[1] for r in reihen], y=namen, orientation="h", text=[r[2] for r in reihen], textposition="outside", cliponaxis=False,
        marker=dict(color=[FARBE_BALKEN_HERVOR if n in hervor else FARBE_BALKEN for n in namen],
                    pattern=dict(shape=["/" if n in hervor else "" for n in namen])),
        hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_xaxes(title_text="Runden bis zum sicheren Fang", range=[0, ACHSE_BIS], fixedrange=True, zeroline=False)
    fig.update_yaxes(autorange="reversed", fixedrange=True, automargin=True)
    fig.update_layout(height=hoehe or 70 + 46 * len(namen), margin=dict(l=10, r=10, t=10, b=10), showlegend=False, plot_bgcolor="rgba(0,0,0,0)",
                      dragmode=False, bargap=0.3)
    return fig

FARBE_JAEGER = "#1f6fd1"
FARBE_FLUECHTIGER = "#f28e2b"
FARBE_HOF = "rgba(242,142,43,0.30)"
FARBE_HOF_RAND = "#f28e2b"
FARBE_STRECKE = "rgba(128,128,128,0.85)"
FARBE_MARKIERT = "#b5338a"
FARBE_STATION = "#ffffff"
FARBE_STATION_RAND = "#4a4a4a"
FARBE_GRAU = "#c9c9c9"
FARBE_PFEIL = "#777777"
# je Verkehrsmittel (Farbe, Strichart); Reihenfolge = Nummer der Art
ARTEN_STIL = (("#3a7d44", "solid"), ("#8c5a2b", "dash"), ("#6a5acd", "dot"), ("#00838f", "dashdot"))

GROESSE_STATION = 30
GROESSE_FIGUR = 34
GROESSE_HOF = 54


def jaeger_namen(anzahl):
    """„Jäger“ bei einem, sonst J1, J2, …"""
    return ["Jäger"] if anzahl == 1 else [f"J{i + 1}" for i in range(anzahl)]


def _linie(positionen, paare):
    xs, ys = [], []
    for u, v in paare:
        xs += [positionen[u][0], positionen[v][0], None]
        ys += [positionen[u][1], positionen[v][1], None]
    return xs, ys


def _paar(u, v):
    return (min(u, v), max(u, v))


def _strecken_spuren(netz, positionen, markiert, markiert_name, markiert_strich, art_namen):
    markiert = [_paar(u, v) for u, v in markiert]
    spuren = []
    if art_namen:
        for art, name in enumerate(art_namen):
            paare = [(u, v) for u, v, a in netz[1] if a == art and (u, v) not in markiert]
            if paare:
                farbe, strich = ARTEN_STIL[art % len(ARTEN_STIL)]
                xs, ys = _linie(positionen, paare)
                spuren.append(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=farbe, width=4, dash=strich), name=name, hoverinfo="skip"))
    else:
        paare = [(u, v) for u, v, _ in netz[1] if (u, v) not in markiert]
        if paare:
            xs, ys = _linie(positionen, paare)
            spuren.append(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=FARBE_STRECKE, width=4), name="Strecke", hoverinfo="skip"))
    if markiert:
        xs, ys = _linie(positionen, markiert)
        spuren.append(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=FARBE_MARKIERT, width=6, dash=markiert_strich), name=markiert_name,
                                 hoverinfo="skip"))
    return spuren


def stadtplan(netz, positionen, *, jaeger=(), fluechtiger=None, moeglich=(), moeglich_name="Mögliche Standorte", markiert=(), markiert_name="Markierte Strecke",
              markiert_strich="dashdot", art_namen=None, beschriftung=None, grau=(), pfeile=(), hoehe=440):
    """Die Figur.

    jaeger: Stationen der Jäger (mehrere auf einer Station erlaubt); fluechtiger: seine Station oder None; moeglich: Stationen mit Hof;
    markiert: Strecken (u, v), die hervorgehoben werden (auch solche, die nicht im Netz liegen, etwa gesperrte);
    art_namen: Namen der Verkehrsmittel je Art (dann Farbe und Strichart je Art); beschriftung: {Station: Text unter der Station};
    grau: ausgeblendete Stationen; pfeile: Paare (von, nach)."""
    n = netz[0]
    fig = go.Figure()
    xs_alle, ys_alle = [p[0] for p in positionen], [p[1] for p in positionen]
    # unsichtbare Ecken halten den Rand frei (Achsen mit gleichem Maßstab vertragen keinen festen Bereich)
    fig.add_trace(go.Scatter(x=[min(xs_alle) - 0.5, max(xs_alle) + 0.5], y=[min(ys_alle) - 0.5, max(ys_alle) + 0.6], mode="markers",
                             marker=dict(opacity=0), hoverinfo="skip", showlegend=False))
    moeglich = sorted(set(moeglich))
    if moeglich:
        fig.add_trace(go.Scatter(x=[positionen[v][0] for v in moeglich], y=[positionen[v][1] for v in moeglich], mode="markers", name=moeglich_name,
                                 marker=dict(size=GROESSE_HOF, color=FARBE_HOF, line=dict(color=FARBE_HOF_RAND, width=2)), hoverinfo="skip"))
    for spur in _strecken_spuren(netz, positionen, markiert, markiert_name, markiert_strich, art_namen):
        fig.add_trace(spur)
    grau = set(grau)
    hell = [v for v in range(n) if v not in grau]
    for stationen, name, fuellung, rand in ((hell, "Station", FARBE_STATION, FARBE_STATION_RAND), (sorted(grau), "Entfernte Station", FARBE_GRAU, "#8a8a8a")):
        if stationen:
            fig.add_trace(go.Scatter(x=[positionen[v][0] for v in stationen], y=[positionen[v][1] for v in stationen], mode="markers+text", name=name,
                                     marker=dict(size=GROESSE_STATION, color=fuellung, line=dict(color=rand, width=2)),
                                     text=[str(v) for v in stationen], textfont=dict(color="#111111", size=13), textposition="middle center",
                                     hovertemplate="Station %{text}<extra></extra>"))

    namen = jaeger_namen(len(jaeger))
    je_station = {}
    for name, v in zip(namen, jaeger):
        je_station.setdefault(v, []).append(name)
    if je_station:
        orte = sorted(je_station)
        fig.add_trace(go.Scatter(x=[positionen[v][0] for v in orte], y=[positionen[v][1] for v in orte], mode="markers+text", name="Jäger",
                                 marker=dict(symbol="square", size=GROESSE_FIGUR, color=FARBE_JAEGER, line=dict(color="#ffffff", width=2)),
                                 text=[str(v) for v in orte], textfont=dict(color="#ffffff", size=13), textposition="middle center",
                                 hovertext=[f"{' + '.join(je_station[v])} auf Station {v}" for v in orte], hoverinfo="text"))
    gefangen = fluechtiger is not None and fluechtiger in je_station
    if fluechtiger is not None:
        x, y = positionen[fluechtiger]
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", name="Flüchtiger",
                                 marker=dict(symbol="circle", size=GROESSE_FIGUR - 9 if gefangen else GROESSE_FIGUR, color=FARBE_FLUECHTIGER,
                                             line=dict(color="#111111", width=2)),
                                 text=[str(fluechtiger)], textfont=dict(color="#111111", size=13), textposition="middle center",
                                 hovertext=[f"Flüchtiger auf Station {fluechtiger}"], hoverinfo="text"))

    schilder = {v: " + ".join(namen_) for v, namen_ in je_station.items()}
    if fluechtiger is not None:
        schilder[fluechtiger] = f"{schilder[fluechtiger]} fängt ihn" if gefangen else "Flüchtiger"
    for v in sorted(schilder):
        x, y = positionen[v]
        fig.add_annotation(x=x, y=y, text=schilder[v], showarrow=False, yshift=29, font=dict(size=13, color="#111111"), bgcolor="rgba(255,255,255,0.9)",
                           bordercolor=FARBE_FLUECHTIGER if v == fluechtiger else FARBE_JAEGER, borderwidth=1, borderpad=2)
    for v in sorted(beschriftung or {}):
        x, y = positionen[v]
        fig.add_annotation(x=x, y=y, text=beschriftung[v], showarrow=False, yshift=-29, font=dict(size=12, color="#111111"), bgcolor="rgba(255,255,255,0.9)")
    for von, nach in pfeile:
        fig.add_annotation(x=positionen[nach][0], y=positionen[nach][1], ax=positionen[von][0], ay=positionen[von][1], xref="x", yref="y", axref="x",
                           ayref="y", text="", showarrow=True, arrowhead=3, arrowsize=1.2, arrowwidth=2.5, arrowcolor=FARBE_PFEIL, standoff=18,
                           startstandoff=18)

    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    fig.update_layout(height=hoehe, margin=dict(l=5, r=5, t=5, b=5), plot_bgcolor="rgba(0,0,0,0)", dragmode=False,
                      legend=dict(orientation="h", y=-0.02, x=0.5, xanchor="center", yanchor="top", itemclick=False, itemdoubleclick=False,
                                  itemsizing="constant"))
    return fig
