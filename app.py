"""Suchbäume im Gleichgewicht: Zufall, Drehregeln, Zugriffsmuster - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fünf Experimente: Reihenfolge und Struktur, wie viel Zufall ein Suchbaum braucht, mittlere Tiefe gut und Höhe schlecht (exakter Zufallsbaum), Zugriffsmuster (Splay gegen AVL gegen Optimum),
Löschen als benannte Falle. Aufbau und Regeln: DEMO-PLAYBOOK §2. Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import sbg_constants as C
import sbg_evaluation as ev
import sbg_exact as X
import sbg_orders as O
import sbg_tables as TB
import sbg_texts as TX
import sbg_visualization as V
from sbg_layout import dunkles_design, kopf_css
from sbg_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from sbg_stats import de, de_int

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Suchbäume im Gleichgewicht – Sebastian Hanisch", layout="wide")


# --- zwischengespeicherte Rechnungen (Schlüssel = alle Eingaben inklusive Zufalls-Seed) ----------------------------------------------------

@st.cache_data(show_spinner=False)
def _tables():
    return TB.load()


@st.cache_data(show_spinner=False)
def _hand():
    return ev.hand_example()


@st.cache_data(show_spinner=False)
def _order_rows(reihenfolge, n, seed):
    return ev.order_rows(reihenfolge, n, seed)


@st.cache_data(show_spinner=False)
def _example(struktur, reihenfolge, n, seed):
    return ev.example_build(struktur, reihenfolge, n, seed)


@st.cache_data(show_spinner=False)
def _mc(n, seed):
    return ev.mc_trees(n, C.MC_TREES, seed)


@st.cache_data(show_spinner=False)
def _pmf(n):
    return X.height_pmf(n)


@st.cache_data(show_spinner=False)
def _quick(n, seed):
    return ev.quicksort_check(n, seed)


@st.cache_data(show_spinner=False)
def _delete_live(regel, seed):
    return ev.delete_live(regel, seed)


def _show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


def _fmt(x, d=2):
    return "–" if x is None else de(x, d)


def _name(s):
    return C.STRUKTUR_NAMEN[s]


# --- Kopf, Einleitung, „So funktioniert“ ------------------------------------------------------------------------------------------------------

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(TX.TITLE)
st.markdown(TX.INTRO_MARKDOWN)

T = _tables()
hand = _hand()
with st.expander("So funktioniert ein Suchbaum im Gleichgewicht", expanded=True):
    st.markdown(TX.HOW_MARKDOWN)
    st.markdown("**Von Hand gerechnet (live aus dem Code): die Schlüssel 1 bis 7 aufsteigend eingefügt.**")
    st.dataframe(
        [
            {
                "Struktur": _name(s), "Höhe (Kanten)": hand[s]["height"], "Summe der Tiefen": hand[s]["depth_sum"], "Vergleiche (Summe)": hand[s]["comps"], "Rotationen (Summe)": hand[s]["rot"],
                "Umfärbungen": _fmt(hand[s]["recolor"], 0),
            }
            for s in ("naiv", "avl", "rb", "rb_okasaki", "splay")
        ],
        hide_index=True, width="stretch",
    )
    sa = hand["splay_access_1"]
    st.markdown(
        f"Der naive Baum wird ein Pfad (Höhe 6, {hand['naiv']['comps']} Vergleiche beim Aufbau); AVL und Rot-Schwarz rotieren ({hand['avl']['rot']} und {hand['rb']['rot']} Rotationen) und enden bei Höhe "
        f"{hand['avl']['height']} bzw. {hand['rb']['height']}; Okasaki erreicht für dieselbe Folge Höhe {hand['rb_okasaki']['height']}. Der Splay-Baum wird ebenfalls ein Pfad, hat aber beim Aufbau "
        f"nur je 1 Vergleich und 1 Rotation je Einfügen. Ein Zugriff auf die 1 kostet danach {sa['comps']} Vergleiche und {sa['rot']} Rotationen, der Baum hat dann Höhe {sa['height']} und Tiefensumme {sa['depth_sum']}."
    )
with st.expander("Was heißt hier „Zufallsbaum“? (vier verschiedene Verteilungen)"):
    st.markdown(TX.ZUFALLSBAUM_MARKDOWN)
    i1e5 = T["exact"]["n"].index(100000)
    st.markdown(f"Exakt gerechnet: Höhe des Suchbaums aus zufälliger Einfügefolge bei n = 100 000: {de(T['exact']['e_height'][i1e5], 1)} (Streuung {de(T['exact']['sd_height'][i1e5], 2)}).")

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Experiment 1: Reihenfolge")
    struktur = st.selectbox("Struktur (Zeichnung und Hervorhebung)", C.STRUKTUREN_UI, key="struktur", format_func=_name,
                            help="Die Tabelle zeigt immer alle sechs Strukturen; gezeichnet wird die gewählte (bis n = 31).")
    reihenfolge = st.selectbox("Einfügereihenfolge", O.REIHENFOLGEN, key="reihenfolge",
                               help="aufsteigend: wie Kundennummern in der Anlagereihenfolge. Vertauschungen: n/10 bzw. n zufällige Vertauschungen zweier Positionen.")
    n_order = st.slider("Schlüssel n", *bounds("n_order"), key="n_order", help="Zeichnung bis n = 31; die Tabelle läuft live bis n = 1 000.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed"), key="seed", step=1, help="Wirkt auf Reihenfolgen, Treap-Prioritäten, Monte Carlo und die Live-Probe in Experiment 5.")
    st.button("🎲 Neue Zufallsziehung", width="stretch", on_click=randomize_seed)
    st.header("⚙️ Experiment 2: Wie viel Zufall?")
    unordnung_modus = st.selectbox("Art der Unordnung", C.UNORDNUNG_MODI, key="unordnung_modus", help="Vertauschungen in einer sortierten Folge oder aufsteigende Blöcke, innen gemischt.")
    s_swaps = st.select_slider("Vertauschungen s (Art: Vertauschungen)", options=C.S_SWAP_OPTIONS, key="s_swaps", help="Zufällige Vertauschungen zweier Positionen in 2 000 sortierten Schlüsseln.")
    b_block = st.select_slider("Blockgröße b (Art: Blöcke)", options=C.BLOCK_OPTIONS, key="b_block", help="Aufsteigende Blöcke der Größe b, innerhalb jedes Blocks zufällig gemischt.")
    st.header("⚙️ Experiment 3: Zufallsbaum exakt")
    n_exact = st.select_slider("Schlüssel n", options=C.N_EXACT_OPTIONS, key="n_exact", help="Bis n = 3 000 zusätzlich live: Histogramm, Monte Carlo, Quicksort.")
    st.header("⚙️ Experiment 4: Zugriffsmuster")
    muster = st.selectbox("Zugriffsmuster", C.ACCESS_MUSTER, key="muster", help="Zipf: Häufigkeit des Rangs i ∝ 1/i^s; zeitliche Nähe: mit Wahrscheinlichkeit q wird einer der letzten w Schlüssel wiederholt.")
    st.header("⚙️ Experiment 5: Löschen")
    regel = st.selectbox("Löschregel", C.DELETE_REGELN, key="regel", format_func=lambda r: ev.D.REGEL_NAMEN[r],
                         help="Nachfolger: ein Knoten mit zwei Kindern wird immer durch seinen Nachfolger ersetzt; Münzwurf: Nachfolger oder Vorgänger je mit Wahrscheinlichkeit 1/2; Treap: Rotieren nach unten.")
    n_delete = st.select_slider("Schlüssel n", options=C.N_DELETE_OPTIONS, key="n_delete", help="Eingefrorene Tabellen für n = 64, 128, 256, 512.")

sync_query_params({k: st.session_state[k] for k in (
    "struktur", "reihenfolge", "n_order", "seed", "unordnung_modus", "s_swaps", "b_block", "n_exact", "muster", "regel", "n_delete")})
seed = int(seed)

# --- Experiment 1 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Die Reihenfolge entscheidet")
st.caption(f"{TX.EXP1_CAPTION} Zufalls-Seed {seed}.")
with st.spinner("Baut die sechs Bäume …"):
    rows = _order_rows(reihenfolge, int(n_order), seed)
by_s = {r.struktur: r for r in rows}
sel = by_s[struktur]
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Höhe ({_name(struktur)})", _fmt(sel.height, 1 if sel.folgen > 1 else 0))
c2.metric("Mittlere Tiefe (Wurzel 0)", _fmt(sel.mean_depth, 2))
c3.metric("Vergleiche je Einfügen", _fmt(sel.comps, 2))
c4.metric("Rotationen je Einfügen", _fmt(sel.rot, 2))
if int(n_order) <= C.N_DRAW_MAX:
    d1, d2 = st.columns(2)
    d1.plotly_chart(V.build_tree(_example(struktur, reihenfolge, int(n_order), seed), _name(struktur)), width="stretch", key="tree_sel")
    d2.plotly_chart(V.build_tree(_example("naiv", reihenfolge, int(n_order), seed), "Naiver Suchbaum (zum Vergleich)"), width="stretch", key="tree_naiv")
    st.caption("Waagerecht die Schlüsselordnung, senkrecht die Tiefe (Wurzel oben); gezeichnet ist die erste Folge. Rot-Schwarz-Knoten sind rot oder schwarz gefüllt.")
ref1 = ev.order_reference(int(n_order))
st.plotly_chart(V.build_order_bars(rows, ref1["optimal_height"], int(n_order)), width="stretch", key="order_bars")
st.dataframe(
    [
        {
            "Struktur": r.label, "Folgen": r.folgen, "Höhe (Kanten)": _fmt(r.height, 1 if r.folgen > 1 else 0), "mittlere Tiefe (Wurzel 0)": _fmt(r.mean_depth, 2),
            "Vergleiche je Einfügen": _fmt(r.comps, 2), "Rotationen je Einfügen": _fmt(r.rot, 2), "Umfärbungen je Einfügen": _fmt(r.recolor, 2),
        }
        for r in rows
    ],
    hide_index=True, width="stretch",
)
st.caption(
    f"Maßstab bei n = {int(n_order)}: optimale Höhe {ref1['optimal_height']}, optimale mittlere Tiefe {de(ref1['optimal_mean_depth'], 2)}, Zufallsbaum (exakt) {de(ref1['random_mean_depth'], 2)}, "
    f"größter AVL-Baum {ref1['avl_max_height']}. Okasaki zählt Rotationen nach Muster und keine Umfärbungen; beim Splay-Baum ist je Einfügen die Zahl der Rotationen gleich der Zahl der Vergleiche (Tiefe des neuen Knotens)."
)
_show(ev.verdict_order(rows, reihenfolge, int(n_order)))
with st.expander(f"Eingefroren: dieselbe Reihenfolge bei n = {C.N_TABLE:,} und n = {C.N_TABLE_BIG:,}".replace(",", " ")):
    for key, n_big, titel in (("order_table", C.N_TABLE, f"n = {C.N_TABLE}"), ("order_big", C.N_TABLE_BIG, f"n = {C.N_TABLE_BIG}")):
        block = T[key].get(reihenfolge)
        if not block:
            st.markdown(f"**{titel}:** für diese Reihenfolge nicht gerechnet (naiver Baum bei sortierter Folge: Pfad mit n (n − 1)/2 Vergleichen, nicht ausgeführt).")
            continue
        st.markdown(f"**{titel}**, Reihenfolge „{reihenfolge}“, Folgen je Zelle: {', '.join(sorted({str(c['folgen']) for c in block.values()}))}; optimale Höhe {X.optimal_height(n_big)}.")
        st.dataframe(
            [
                {"Struktur": _name(s), "Höhe (Kanten)": _fmt(c["height"], 1), "mittlere Tiefe": _fmt(c["mean_depth"], 2), "Vergleiche je Einfügen": _fmt(c["comps"], 2),
                 "Rotationen je Einfügen": _fmt(c["rot"], 2), "Umfärbungen je Einfügen": _fmt(c["recolor"], 2)}
                for s, c in block.items()
            ],
            hide_index=True, width="stretch",
        )

st.markdown("---")

# --- Experiment 2 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Wie viel Zufall braucht ein Suchbaum?")
st.caption(TX.EXP2_CAPTION)
D2 = T["disorder"]
wert2 = int(s_swaps) if unordnung_modus == "Vertauschungen" else int(b_block)
cell2 = (D2["swaps"] if unordnung_modus == "Vertauschungen" else D2["blocks"])[str(wert2)]
m1, m2, m3 = st.columns(3)
m1.metric("Naiv: mittlere Tiefe (Wurzel 0)", de(cell2["naiv_mean_depth"], 1), delta=f"± {de(cell2['naiv_mean_depth_se'], 1)} (Standardfehler)", delta_color="off")
m2.metric("Zufallsbaum (exakt)", de(D2["random_mean_depth"], 2))
m3.metric("Treap (8 Folgen)", de(cell2["treap_mean_depth"], 2))
st.plotly_chart(V.build_disorder(unordnung_modus, D2), width="stretch", key="disorder_chart")
_show(ev.verdict_disorder(unordnung_modus, wert2, cell2, ev.disorder_reference(T)))
with st.expander("Alle Zellen dieser Tabelle"):
    data = D2["swaps"] if unordnung_modus == "Vertauschungen" else D2["blocks"]
    st.dataframe(
        [
            {("s" if unordnung_modus == "Vertauschungen" else "b"): k, "Folgen": c["folgen"], "naiv: mittlere Tiefe": de(c["naiv_mean_depth"], 2), "Standardfehler": de(c["naiv_mean_depth_se"], 2),
             "kleinste Folge": de(c["naiv_mean_depth_min"], 1), "größte Folge": de(c["naiv_mean_depth_max"], 1), "naiv: Höhe": de(c["naiv_height"], 1), "Treap: mittlere Tiefe": de(c["treap_mean_depth"], 2)}
            for k, c in sorted(data.items(), key=lambda kv: int(kv[0]))
        ],
        hide_index=True, width="stretch",
    )

st.markdown("---")

# --- Experiment 3 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Mittlere Tiefe gut, Höhe schlecht")
st.caption(TX.EXP3_CAPTION)
row3 = ev.exact_row(T, int(n_exact))
e1, e2, e3, e4 = st.columns(4)
e1.metric("Mittlere Tiefe, Zufallsbaum", de(row3["random_mean_depth"], 2), delta=f"{de(row3['ratio_depth0'], 2)}-fach optimal", delta_color="off")
e2.metric("Erwartete Höhe, Zufallsbaum", de(row3["e_height"], 2), delta=f"Streuung {de(row3['sd_height'], 2)}", delta_color="off")
e3.metric("Optimale Höhe", str(row3["optimal_height"]))
e4.metric("Größter AVL-Baum", str(row3["avl_max_height"]))
st.plotly_chart(V.build_exact(T), width="stretch", key="exact_chart")
_show(ev.verdict_exact(row3))
st.caption(
    f"Höhe ÷ ln n = {de(row3['height_over_ln_n'], 2)} bei n = {int(n_exact)}, das sind {de(row3['share_of_alpha'], 2)} von α = {de(C.LITERATUR_ALPHA, 3)} (α aus der Literatur, Lesestufe S: nur Suchtreffer; der Rest der Formel α ln n − β ln ln n + O(1) ist hier groß)."
)
if int(n_exact) <= C.N_MC_MAX:
    with st.spinner("Rechnet die exakte Verteilung und 100 zufällige Bäume …"):
        pmf = _pmf(int(n_exact))
        mc = _mc(int(n_exact), seed)
        qk = _quick(min(int(n_exact), 1000), seed)
    cc1, cc2 = st.columns(2)
    cc1.plotly_chart(V.build_height_hist(pmf, int(n_exact), row3["optimal_height"]), width="stretch", key="height_hist")
    with cc2:
        st.markdown("**Gegenprobe: 100 zufällige Folgen (Monte Carlo)**")
        st.dataframe(
            [
                {"Größe": "Höhe", "exakt": de(row3["e_height"], 2), f"Monte Carlo ({mc['trees']} Bäume)": f"{de(mc['height'], 2)} ± {de(mc['height_se'], 2)}"},
                {"Größe": "mittlere Tiefe", "exakt": de(row3["random_mean_depth"], 3), f"Monte Carlo ({mc['trees']} Bäume)": f"{de(mc['mean_depth'], 3)} ± {de(mc['mean_depth_se'], 3)}"},
            ],
            hide_index=True, width="stretch",
        )
        st.caption("Der Monte-Carlo-Wert nutzt ein zweites Verfahren (Cartesian Tree der Einfügezeitpunkte statt Einfügen); ± ist der Standardfehler.")
    st.markdown(
        f"**Quicksort-Brücke** (n = {qk['n']}, erstes Element als Pivot, eine zufällige Folge): {qk['quicksort']} Vergleiche von Quicksort = Summe der Tiefen des Suchbaums derselben Folge ({qk['depth_sum']}); "
        f"Erwartungswert 2(n+1)H_n − 4n = {de(qk['expected'], 1)}. Gleich ist die **Vergleichszahl** (Tiefensumme), nicht die Rekursionstiefe von Quicksort."
    )
with st.expander("Eingefrorene Tabelle (alle n der Auswahl)"):
    st.dataframe(
        [
            {
                "n": de_int(n), "mittlere Tiefe Zufallsbaum": de(X.random_mean_depth(n), 2), "mittlere Tiefe optimal": de(X.optimal_mean_depth(n), 2),
                "Verhältnis (Wurzel 0)": de(X.random_mean_depth(n) / X.optimal_mean_depth(n), 3), "erwartete Höhe": de(T["exact"]["e_height"][T["exact"]["n"].index(n)], 2),
                "Streuung der Höhe": de(T["exact"]["sd_height"][T["exact"]["n"].index(n)], 2), "optimale Höhe": X.optimal_height(n), "größter AVL-Baum": X.avl_max_height(n),
                "2 log₂(n+1) − 1": de(X.rb_height_bound(n), 2),
            }
            for n in C.N_EXACT_OPTIONS
        ],
        hide_index=True, width="stretch",
    )

st.markdown("---")

# --- Experiment 4 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Wer lernt, was heiß ist?")
st.caption(TX.EXP4_CAPTION)
A4 = T["access"]["cells"]
a_sel = ev.access_numbers(A4[muster])
f1, f2, f3, f4 = st.columns(4)
f1.metric("Splay: Vergleiche je Zugriff", de(a_sel["splay"], 2), delta=f"± {de(a_sel['splay_se'], 2)} (Standardfehler)", delta_color="off")
f2.metric("Splay: Rotationen je Zugriff", de(a_sel["splay_rot"], 2))
f3.metric("AVL: Vergleiche je Zugriff", de(a_sel["avl"], 2))
f4.metric("Statisch optimal (Knuth)", de(a_sel["opt"], 2))
st.plotly_chart(V.build_access(A4, list(C.ACCESS_MUSTER)), width="stretch", key="access_chart")
st.dataframe(
    [
        {
            "Zugriffsmuster": k, "statisch optimal": de(c["optimum"], 2), "AVL (Vergleiche)": de(c["avl"], 2), "Splay: Vergleiche": f"{de(c['splay'], 2)} ± {de(c['splay_se'], 2)}",
            "Splay: Rotationen": de(c["splay_rot"], 2), "Splay: Vergleiche + Rotationen": de(c["splay"] + c["splay_rot"], 2), "Splay ÷ Optimum (Vergleiche)": de(c["splay"] / c["optimum"], 2),
            "Band des Optimums (20 Zuordnungen)": (f"{de(c['optimum_assign_min'], 2)} bis {de(c['optimum_assign_max'], 2)}" if c["kind"] == "zipf" else "–"),
        }
        for k, c in A4.items()
    ],
    hide_index=True, width="stretch",
)
_show(ev.verdict_access(muster, A4))
rl = A4["aufsteigende Rundläufe"]
st.caption(
    f"Rundläufe: Runde 1 kostet den Splay-Baum {de(rl['splay_first'], 2)} Vergleiche je Zugriff (aus einer zufälligen Form), jede weitere {de(rl['splay'], 2)}; AVL {de(rl['avl'], 2)}. "
    "Zeitliche Nähe: das statische Optimum wird für die Häufigkeiten der ganzen Folge berechnet und kennt ihre Reihenfolge nicht."
)

st.markdown("---")

# --- Experiment 5 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Löschen – bleibt „zufällig“ zufällig? (benannte Falle)")
st.caption(TX.EXP5_CAPTION)
B5 = T["delete"][str(int(n_delete))]
st.plotly_chart(V.build_delete(B5), width="stretch", key="delete_chart")
last = len(B5["marken"]) - 1
st.dataframe(
    [
        {
            "Regel": ev.D.REGEL_NAMEN[r], "Folgen": B5["folgen"], "Runden": de_int(B5["marken"][last]),
            "mittlere Tiefe nach den letzten Runden": f"{de(B5['regeln'][r]['mean'][last], 2)} ± {de(B5['regeln'][r]['se'][last], 2)}",
            "exakter Zufallsbaum": de(B5["referenz"], 2),
            "Abstand zum Zufallsbaum (Basis: Zufallsbaum)": f"{de((B5['regeln'][r]['mean'][last] / B5['referenz'] - 1) * 100, 1)} %",
        }
        for r in B5["regeln"]
    ],
    hide_index=True, width="stretch",
)
_show(ev.verdict_delete(B5, regel))
with st.expander("Verlauf über die Runden (alle Marken, alle Regeln)"):
    st.dataframe(
        [
            {"Runden": de_int(m), "Vielfache von n²": de(f, 2), **{ev.D.REGEL_NAMEN[r]: f"{de(B5['regeln'][r]['mean'][i], 2)} ± {de(B5['regeln'][r]['se'][i], 2)}" for r in B5["regeln"]}}
            for i, (m, f) in enumerate(zip(B5["marken"], B5["faktoren"]))
        ],
        hide_index=True, width="stretch",
    )
    st.caption("Der Verlauf steigt oder fällt nicht gleichmäßig: einzelne Marken dürfen vom Endwert abweichen; Band und Folgenzahl stehen im Verdikt.")
with st.expander("Live-Probe: n = 64, 4 Folgen, 2 n² Runden"):
    st.caption("Rechnet mit dem Zufalls-Seed der Seitenleiste und der gewählten Löschregel (einige Zehntelsekunden); 4 Folgen sind wenig, das Band ist breit.")
    if st.button("Live-Probe rechnen", key="delete_live_button"):
        live = _delete_live(regel, seed)
        _show(ev.verdict_delete(live, regel))

st.markdown("---")

# --- Grenzen ----------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(TX.ASSUMPTIONS_MARKDOWN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(TX.FORMULAS_LESEHILFE)
    st.markdown(TX.FORMULAS_MARKDOWN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
