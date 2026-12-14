"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben.
Bäume: Tiefe senkrecht (Wurzel oben), waagerecht die Schlüsselordnung (Inorder-Rang); Beschriftungen als Annotationen. Rot-Schwarz-Knoten sind rot bzw. schwarz gefüllt."""

import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import sbg_constants as C
from sbg_trees import RED, nodes_for_drawing

FONT_NODE = dict(size=10)


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=legend, legend=dict(orientation="h", y=-0.25))
    return lock_axes(fig)


def tree_layout(nodes):
    """Positionen der Knoten: x = Rang des Schlüssels in der Inorder-Folge, y = −Tiefe. Rückgabe {Schlüssel: (x, y)}."""
    ranks = {k: i for i, k in enumerate(sorted(n[0] for n in nodes))}
    return {k: (float(ranks[k]), -float(d)) for k, d, _p, _c in nodes}


def build_tree(built, titel=""):
    """Zeichnung eines Baums mit höchstens 31 Knoten; Rot-Schwarz-Knoten rot bzw. schwarz gefüllt, die übrigen in der Farbe der Struktur."""
    nodes = nodes_for_drawing(built)
    fig = go.Figure()
    if not nodes:
        return _base(fig, legend=False)
    pos = tree_layout(nodes)
    xs, ys = [], []
    for key, _d, par, _c in nodes:
        if par is not None:
            xs += [pos[par][0], pos[key][0], None]
            ys += [pos[par][1], pos[key][1], None]
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="rgba(128,128,128,0.8)", width=1.4), hoverinfo="skip", showlegend=False))
    colors = []
    for _k, _d, _p, col in nodes:
        if col is None:
            colors.append(C.STRUKTUR_FARBEN.get(built.struktur, C.COLOR_LINE))
        else:
            colors.append("#d1495b" if col == RED else "#222222")
    fig.add_trace(go.Scatter(
        x=[pos[k][0] for k, *_ in nodes], y=[pos[k][1] for k, *_ in nodes], mode="markers+text", text=[str(k + 1) for k, *_ in nodes], textposition="middle center",
        textfont=dict(color="white", size=9), marker=dict(size=17, color=colors, line=dict(color="white", width=1)),
        hovertemplate=[f"Schlüssel {k + 1}, Tiefe {d}<extra></extra>" for k, d, *_ in nodes], showlegend=False,
    ))
    height = max(n[1] for n in nodes)
    fig.update_xaxes(visible=False, range=[-0.8, len(nodes) - 0.2], fixedrange=True)
    fig.update_yaxes(visible=False, range=[-height - 0.7, 0.7], fixedrange=True)
    fig.update_layout(height=max(220, min(560, 62 * (height + 1) + 40)), margin=dict(l=5, r=5, t=28 if titel else 5, b=5), title=dict(text=titel, font=dict(size=13)), plot_bgcolor="rgba(0,0,0,0)")
    return fig


def build_order_bars(rows, optimal_height, n):
    """Höhe je Struktur (Kanten), logarithmische Achse, dazu die optimale Höhe als Linie."""
    fig = go.Figure(go.Bar(
        x=[r.label for r in rows], y=[max(r.height, 0.5) for r in rows], marker_color=[C.STRUKTUR_FARBEN[r.struktur] for r in rows],
        text=[f"{r.height:.1f}".replace(".", ",") if r.height != int(r.height) else str(int(r.height)) for r in rows], textposition="outside",
        hovertemplate="%{x}: Höhe %{y}<extra></extra>",
    ))
    fig.add_hline(y=max(optimal_height, 0.5), line=dict(color=C.COLOR_OPT, dash="dash", width=1.4), annotation_text=f"optimale Höhe {optimal_height}", annotation_position="top left")
    fig.update_yaxes(title_text="Höhe (Kanten, logarithmisch)", type="log", range=[math.log10(0.5), math.log10(max(n, 4)) + 0.25])
    fig.update_xaxes(tickangle=-20)
    return _base(fig, height=330, legend=False)


def build_disorder(modus, block):
    """Mittlere Tiefe des naiven Baums gegen die Zahl der Vertauschungen bzw. die Blockgröße (beide Achsen logarithmisch), mit ± Standardfehler und dem exakten Zufallsbaum."""
    data = block["swaps"] if modus == "Vertauschungen" else block["blocks"]
    keys = sorted(data, key=int)
    xs = [max(int(k), 0.5) for k in keys]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=xs, y=[data[k]["naiv_mean_depth"] for k in keys], mode="lines+markers", name="naiver Baum", line=dict(color=C.COLOR_NAIV),
        error_y=dict(type="data", array=[data[k]["naiv_mean_depth_se"] for k in keys], visible=True),
        hovertemplate="%{x}: mittlere Tiefe %{y:.2f}<extra></extra>",
    ))
    fig.add_hline(y=block["random_mean_depth"], line=dict(color=C.COLOR_AVL, dash="dash", width=1.4), annotation_text="Zufallsbaum (exakt)", annotation_position="bottom right")
    fig.add_hline(y=block["optimal_mean_depth"], line=dict(color=C.COLOR_OPT, dash="dot", width=1.2), annotation_text="optimal", annotation_position="bottom left")
    fig.update_xaxes(title_text="Zahl der Vertauschungen s" if modus == "Vertauschungen" else "Blockgröße b", type="log")
    fig.update_yaxes(title_text="mittlere Tiefe (Wurzel 0)", type="log")
    return _base(fig, height=340)


def build_exact(tables):
    """Links mittlere Tiefe (Zufallsbaum exakt, optimal), rechts Höhe (erwartet, optimal, größter AVL-Baum, Rot-Schwarz-Schranke), jeweils gegen n (logarithmisch)."""
    import sbg_exact as X

    ex = tables["exact"]
    ns = ex["n"]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("mittlere Tiefe (Wurzel 0)", "Höhe (Kanten)"), horizontal_spacing=0.1)
    fig.add_trace(go.Scatter(x=ns, y=[X.random_mean_depth(n) for n in ns], name="Zufallsbaum (exakt)", line=dict(color=C.COLOR_NAIV)), 1, 1)
    fig.add_trace(go.Scatter(x=ns, y=[X.optimal_mean_depth(n) for n in ns], name="optimal", line=dict(color=C.COLOR_OPT, dash="dot")), 1, 1)
    fig.add_trace(go.Scatter(x=ns, y=ex["e_height"], name="Zufallsbaum: erwartete Höhe (exakt)", line=dict(color=C.COLOR_NAIV)), 1, 2)
    fig.add_trace(go.Scatter(x=ns, y=[X.optimal_height(n) for n in ns], name="optimale Höhe", line=dict(color=C.COLOR_OPT, dash="dot")), 1, 2)
    fig.add_trace(go.Scatter(x=ns, y=[X.avl_max_height(n) for n in ns], name="größter AVL-Baum", line=dict(color=C.COLOR_AVL)), 1, 2)
    fig.add_trace(go.Scatter(x=ns, y=[X.rb_height_bound(n) for n in ns], name="2 log₂(n+1) − 1 (Rot-Schwarz-Schranke)", line=dict(color=C.COLOR_RB, dash="dash")), 1, 2)
    fig.update_xaxes(type="log", title_text="Schlüssel n")
    return _base(fig, height=360)


def build_height_hist(pmf, n, optimal_height):
    """Exakte Verteilung der Höhe des Zufallsbaums (live bis n = 3 000); die optimale Höhe als Linie."""
    fig = go.Figure(go.Bar(x=list(range(len(pmf))), y=pmf, marker_color=C.COLOR_NAIV, hovertemplate="Höhe %{x}: Wahrscheinlichkeit %{y:.4f}<extra></extra>"))
    fig.add_vline(x=optimal_height, line=dict(color=C.COLOR_OPT, dash="dash", width=1.4), annotation_text="optimal", annotation_position="top")
    fig.update_xaxes(title_text="Höhe (Kanten)")
    fig.update_yaxes(title_text="Wahrscheinlichkeit")
    return _base(fig, height=300, legend=False)


def build_access(cells, labels):
    """Erwartete Vergleiche je Zugriff je Zugriffsmuster: statisch optimal, AVL, Splay (nur Vergleiche), Splay (Vergleiche + Rotationen)."""
    fig = go.Figure()
    fig.add_trace(go.Bar(name="statisch optimal (Knuth)", x=labels, y=[cells[k]["optimum"] for k in labels], marker_color=C.COLOR_OPT))
    fig.add_trace(go.Bar(name="AVL (keine Rotation beim Zugriff)", x=labels, y=[cells[k]["avl"] for k in labels], marker_color=C.COLOR_AVL))
    fig.add_trace(go.Bar(name="Splay: Vergleiche", x=labels, y=[cells[k]["splay"] for k in labels], marker_color=C.COLOR_SPLAY))
    fig.add_trace(go.Bar(name="Splay: Vergleiche + Rotationen", x=labels, y=[cells[k]["splay"] + cells[k]["splay_rot"] for k in labels], marker_color="#9ecae9"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="je Zugriff")
    fig.update_xaxes(tickangle=-25)
    return _base(fig, height=400)


def build_delete(block, regeln=None):
    """Mittlere Tiefe nach r Runden (r in Vielfachen von n²), je Löschregel mit ± Standardfehler; gestrichelt der exakte Zufallsbaum."""
    names = {"nachfolger": "immer Nachfolger", "muenzwurf": "Münzwurf Nachfolger/Vorgänger", "treap": "Treap"}
    colors = {"nachfolger": C.COLOR_RB, "muenzwurf": C.COLOR_OKASAKI, "treap": C.COLOR_TREAP}
    fig = go.Figure()
    xs = [f for f in block["faktoren"]] if "faktoren" in block else [m / (block["n"] ** 2) for m in block["marken"]]
    for regel in (regeln or block["regeln"]):
        r = block["regeln"][regel]
        fig.add_trace(go.Scatter(
            x=xs, y=r["mean"], mode="lines+markers", name=names[regel], line=dict(color=colors[regel]),
            error_y=dict(type="data", array=r["se"], visible=True), hovertemplate="%{x} n²: %{y:.2f}<extra></extra>",
        ))
    fig.add_hline(y=block["referenz"], line=dict(color=C.COLOR_OPT, dash="dash", width=1.4), annotation_text="Zufallsbaum (exakt)", annotation_position="top left")
    fig.update_xaxes(title_text="Runden in Vielfachen von n² (Lösch-Einfüge-Paare)")
    fig.update_yaxes(title_text="mittlere Tiefe (Wurzel 0)")
    return _base(fig, height=340)
