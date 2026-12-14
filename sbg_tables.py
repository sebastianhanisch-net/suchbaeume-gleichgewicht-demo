"""Eingefrorene Messtabellen (data/sbg_tables.json) und ihre Erzeuger.

Alles, was in der App länger als etwa 2 Sekunden dauern würde, ist hier vorgerechnet: die exakte Höhenverteilung bis n = 131 072 (FFT), die Reihenfolge-Tabelle bei n = 2 000 und 20 000,
Experiment 2 mit 100 Folgen je Zelle, die Zugriffsmuster bei n = 1 023 und die Löschläufe bis n = 512. Erzeuger und Prüfer: `tools/sbg_make_tables.py` (`--check` rechnet neu und vergleicht).
Jeder Block nennt Zähler und Nenner seiner Zahlen in den Schlüsseln selbst. Zufall nur über SplitMix64 mit den festen Zufalls-Seeds aus sbg_constants (getrennt nach Zweck).
Summen laufen in Reihenfolge von links nach rechts (sbg_stats), damit die Zahlen auf Windows und Linux gleich ausfallen; nur die FFT-Teile (numpy) weichen im 1e-12-Bereich ab."""

import json
from pathlib import Path

import sbg_constants as C
import sbg_delete as D
import sbg_exact as X
import sbg_knuth as KN
import sbg_orders as O
from sbg_rng import SplitMix64
from sbg_stats import mean, se
from sbg_trees import AVLTree, SplayTree, Treap, build

PATH = Path(__file__).resolve().parent / "data" / "sbg_tables.json"
VERSION = 1


# --------------------------------------------------------------------------------------------- schneller naiver Baum
def naive_depths(folge):
    """(Summe der Tiefen, Höhe) des naiven Suchbaums der Einfügefolge (Schlüssel 0..n-1) über den Cartesian Tree der Einfügezeitpunkte: O(n).
    Zweites Verfahren neben dem echten Einfügen (`NaiveTree`); beide stimmen in tests/test_oracle_trees.py überein. Tiefe der Wurzel = 0."""
    n = len(folge)
    zeit = [0] * n
    for t, k in enumerate(folge):
        zeit[k] = t
    parent = [-1] * n
    stack: list = []
    for i in range(n):
        last = -1
        while stack and zeit[stack[-1]] > zeit[i]:
            last = stack.pop()
        if last != -1:
            parent[last] = i
        if stack:
            parent[i] = stack[-1]
        stack.append(i)
    depth = [0] * n
    total = 0
    height = 0
    for k in folge:                       # Eltern kommen vor ihren Kindern in der Einfügefolge
        p = parent[k]
        d = 0 if p == -1 else depth[p] + 1
        depth[k] = d
        total += d
        if d > height:
            height = d
    return total, height


# --------------------------------------------------------------------------------------------- Block exakt
def exact_block():
    """Erwartete Höhe und Streuung des Zufallsbaums für alle n der Auswahl und der Kurve (eine Rekursion bis 131 072)."""
    top = max(max(C.N_EXACT_OPTIONS), max(C.CURVE_N))
    e, sd = X.height_moments(top)
    ns = sorted(set(C.N_EXACT_OPTIONS) | set(C.CURVE_N))
    return {"n": ns, "e_height": [float(e[n]) for n in ns], "sd_height": [float(sd[n]) for n in ns], "top": top}


# --------------------------------------------------------------------------------------------- Block Reihenfolge
def folgen_fuer(reihenfolge, live=False):
    if reihenfolge in O.DETERMINISTISCH:
        return 1
    if live:
        return C.ORDER_FOLGEN_LIVE
    return C.ORDER_FOLGEN_TABLE.get(reihenfolge, C.ORDER_FOLGEN_TABLE_DEFAULT)


def order_cell(struktur, reihenfolge, n, folgen, seed_order=C.SEED_ORDER, seed_prio=C.SEED_PRIO):
    """Eine Zelle der Reihenfolge-Tabelle: Mittel (und Standardfehler der Höhe) über `folgen` Folgen. Spalten: Höhe (Kanten), mittlere Tiefe (Endzustand, Wurzel 0),
    Vergleiche je Einfügen, Rotationen je Einfügen, Umfärbungen je Einfügen (nur Rot-Schwarz Lehrbuch). Okasaki zählt die Rotationen nach Fall (1, 2, 2, 1)."""
    base = "rb" if struktur == "rb_okasaki" else struktur
    verfahren = "Okasaki" if struktur == "rb_okasaki" else "Lehrbuch"
    hs, mds, cs, rs, recs = [], [], [], [], []
    for r in range(folgen):
        folge = O.reihenfolge(reihenfolge, n, SplitMix64(seed_order + r))
        b = build(base, folge, SplitMix64(seed_prio + r), verfahren)
        hs.append(b.height)
        mds.append(b.depth_sum / n)
        cs.append(b.comps / n)
        rs.append(b.rot / n)
        if b.recolor is not None:
            recs.append(b.recolor / n)
    return {
        "folgen": folgen,
        "height": mean(hs),
        "height_se": se(hs),
        "mean_depth": mean(mds),
        "comps": mean(cs),
        "rot": mean(rs),
        "recolor": mean(recs) if recs else None,
    }


def order_block(n, reihenfolgen, strukturen, folgen_of):
    """{Reihenfolge: {Struktur: Zelle}} für die genannten Reihenfolgen und Strukturen."""
    return {
        o: {s: order_cell(s, o, n, folgen_of(o)) for s in strukturen(o)}
        for o in reihenfolgen
    }


def order_table_block():
    return order_block(C.N_TABLE, O.REIHENFOLGEN, lambda o: C.STRUKTUREN_UI, folgen_fuer)


def order_big_block():
    return order_block(
        C.N_TABLE_BIG,
        tuple(C.BIG_FOLGEN),
        lambda o: tuple(s for s in C.STRUKTUREN_UI if s != "naiv" or o == "zufällig"),
        lambda o: C.BIG_FOLGEN[o],
    )


# --------------------------------------------------------------------------------------------- Block Unordnung
def disorder_cell(modus, wert, n=C.N_DISORDER, folgen=C.DISORDER_FOLGEN):
    """Naiver Baum bei aufsteigender Folge mit `wert` Vertauschungen bzw. Blockgröße `wert`: mittlere Tiefe (Mittel ± SE über die Folgen), Höhe; Treap (echtes Einfügen, wenige Folgen)."""
    folgen = 1 if (modus == "Vertauschungen" and wert == 0) else folgen
    mds, hs = [], []
    for r in range(folgen):
        rng = SplitMix64(C.SEED_DISORDER + r)
        folge = O.vertauschungen(n, wert, rng) if modus == "Vertauschungen" else O.bloecke(n, wert, rng)
        total, h = naive_depths(folge)
        mds.append(total / n)
        hs.append(h)
    tmds = []
    tfolgen = 1 if folgen == 1 else C.DISORDER_TREAP_FOLGEN
    for r in range(tfolgen):
        rng = SplitMix64(C.SEED_DISORDER + r)
        folge = O.vertauschungen(n, wert, rng) if modus == "Vertauschungen" else O.bloecke(n, wert, rng)
        b = build("treap", folge, SplitMix64(C.SEED_PRIO + r))
        tmds.append(b.depth_sum / n)
    return {
        "folgen": folgen,
        "naiv_mean_depth": mean(mds),
        "naiv_mean_depth_se": se(mds),
        "naiv_mean_depth_min": min(mds),
        "naiv_mean_depth_max": max(mds),
        "naiv_height": mean(hs),
        "treap_folgen": tfolgen,
        "treap_mean_depth": mean(tmds),
    }


def disorder_block():
    n = C.N_DISORDER
    return {
        "n": n,
        "random_mean_depth": X.random_mean_depth(n),
        "optimal_mean_depth": X.optimal_mean_depth(n),
        "swaps": {str(s): disorder_cell("Vertauschungen", s) for s in C.S_SWAP_OPTIONS},
        "blocks": {str(b): disorder_cell("Blöcke", b) for b in C.BLOCK_OPTIONS},
    }


# --------------------------------------------------------------------------------------------- Block Zugriffe
def static_cost(w, depth_of_key):
    """Erwartete Vergleiche je Zugriff eines statischen Baums: Summe w[k] (Tiefe[k] + 1), von links nach rechts."""
    total = 0.0
    for k, x in enumerate(w):
        total += x * (depth_of_key[k] + 1)
    return total


def avl_static_depths(n, r):
    """Tiefen (Wurzel 0) eines AVL-Baums, der aus zufälliger Einfügereihenfolge Nummer r entstand."""
    t = AVLTree()
    for k in O.permutation(n, SplitMix64(C.SEED_ORDER + r)):
        t.insert(k)
    d = t.depths_by_key()
    return [d[k] for k in range(n)]


def full_tree_depths(n):
    """Tiefen (Wurzel 0) des vollständigen Baums („voll“: Wurzel in der Schlüsselmitte)."""
    out = [0] * n
    for key, depth, _p, _s in KN.tree_by_chooser(n, KN.chooser_voll(None, None)):
        out[key] = depth - 1
    return out


def splay_run(n, warm, measure, blocks=10):
    """Splay-Baum aus zufälliger Einfügefolge, Warmlauf mit `warm`, Messung mit `measure` in `blocks` Blöcken: (Mittel der Blockmittel, SE, Rotationen je Zugriff, Baum)."""
    t = SplayTree()
    for k in O.permutation(n, SplitMix64(C.SEED_ORDER)):
        t.insert(k)
    for k in warm:
        t.access(k)
    rot0 = t.rot
    m = len(measure) // blocks
    means = []
    for b in range(blocks):
        c = 0
        for k in measure[b * m:(b + 1) * m]:
            c += t.access(k)
        means.append(c / m)
    return mean(means), se(means), (t.rot - rot0) / (m * blocks), t


def zipf_cell(s2):
    n = C.ACCESS_N
    pz = O.zipf_weights(n, s2)
    key_of_rank = O.permutation(n, SplitMix64(C.SEED_ASSIGN + s2))
    w = [0.0] * n
    for r, k in enumerate(key_of_rank):
        w[k] = pz[r]
    opt, _root, _steps = KN.knuth_dp(w)
    opts = []
    for a in range(C.ACCESS_ASSIGNMENTS):
        kr = O.permutation(n, SplitMix64(C.SEED_ASSIGN + 100 * (s2 + 1) + a))
        wa = [0.0] * n
        for r, k in enumerate(kr):
            wa[k] = pz[r]
        opts.append(KN.knuth_dp(wa)[0])
    avl = mean([static_cost(w, avl_static_depths(n, r)) for r in range(C.AVL_TREES)])
    voll = static_cost(w, full_tree_depths(n))
    rg = SplitMix64(C.SEED_ACCESS + s2)
    warm = O.draw_by_weights(rg, pz, key_of_rank, C.ACCESS_WARM_FACTOR * n)
    measure = O.draw_by_weights(rg, pz, key_of_rank, C.ACCESS_MEASURE)
    cs, cse, rot, _t = splay_run(n, warm, measure)
    return {
        "kind": "zipf", "s2": s2, "optimum": opt, "optimum_assign_mean": mean(opts), "optimum_assign_min": min(opts), "optimum_assign_max": max(opts), "assignments": C.ACCESS_ASSIGNMENTS,
        "avl": avl, "voll": voll, "random_tree": X.random_mean_depth(n) + 1.0,
        "splay": cs, "splay_se": cse, "splay_rot": rot,
    }


def rundlauf_cell():
    n = C.ACCESS_N
    t = SplayTree()
    for k in O.permutation(n, SplitMix64(C.SEED_ORDER)):
        t.insert(k)
    runden = []
    rots = []
    for _ in range(5):
        c = 0
        r0 = t.rot
        for k in range(n):
            c += t.access(k)
        runden.append(c / n)
        rots.append((t.rot - r0) / n)
    avl = mean([static_cost([1.0 / n] * n, avl_static_depths(n, r)) for r in range(C.AVL_TREES)])
    return {
        "kind": "rundlauf", "optimum": static_cost([1.0 / n] * n, full_tree_depths(n)), "avl": avl,
        "splay_first": runden[0], "splay": mean(runden[1:]), "splay_se": se(runden[1:]), "splay_rot": mean(rots[1:]), "splay_rot_first": rots[0], "runden": runden,
    }


def temporal_cell(q, w):
    n = C.ACCESS_N
    folge = O.zeitliche_naehe(n, q, w, C.TEMPORAL_ACCESSES, SplitMix64(C.SEED_ACCESS + int(q * 100) + w))
    cnt = [0] * n
    for k in folge:
        cnt[k] += 1
    total = float(len(folge))
    emp = [(c + 1e-9) / (total + n * 1e-9) for c in cnt]
    opt, root, _steps = KN.knuth_dp(emp)
    nodes = KN.tree_by_chooser(n, KN.chooser_optimal(root))
    dopt = [0] * n
    for key, depth, _p, _s in nodes:
        dopt[key] = depth - 1
    opt_emp = 0.0
    for k in range(n):
        opt_emp += cnt[k] * (dopt[k] + 1)
    opt_emp /= total
    ad = [avl_static_depths(n, r) for r in range(C.AVL_TREES)]
    avl = mean([sum(cnt[k] * (d[k] + 1) for k in range(n)) / total for d in ad])
    cs, cse, rot, _t = splay_run(n, folge[:C.TEMPORAL_WARM], folge[C.TEMPORAL_WARM:])
    return {"kind": "temporal", "q": q, "w": w, "optimum": opt_emp, "optimum_dp": opt, "avl": avl, "splay": cs, "splay_se": cse, "splay_rot": rot}


def access_block():
    cells = {}
    for label in C.ACCESS_MUSTER:
        if label in C.ZIPF_S2:
            cells[label] = zipf_cell(C.ZIPF_S2[label])
        elif label in C.TEMPORAL:
            cells[label] = temporal_cell(*C.TEMPORAL[label])
        else:
            cells[label] = rundlauf_cell()
    return {"n": C.ACCESS_N, "cells": cells}


# --------------------------------------------------------------------------------------------- Block Löschen
def delete_block_for(n):
    marken = [int(f * n * n) for f in C.DELETE_MARKEN_FAKTOR[n]]
    folgen = C.DELETE_FOLGEN[n]
    out = {"n": n, "folgen": folgen, "marken": marken, "faktoren": list(C.DELETE_MARKEN_FAKTOR[n]), "referenz": D.referenz(n), "regeln": {}}
    for regel in C.DELETE_REGELN:
        runs = [D.verlauf(regel, n, marken, C.SEED_DELETE + r) for r in range(folgen)]
        out["regeln"][regel] = {
            "mean": [mean([run[i] for run in runs]) for i in range(len(marken))],
            "se": [se([run[i] for run in runs]) for i in range(len(marken))],
        }
    return out


def delete_block():
    return {str(n): delete_block_for(n) for n in C.N_DELETE_OPTIONS}


BLOCKS = {
    "exact": exact_block,
    "order_table": order_table_block,
    "order_big": order_big_block,
    "disorder": disorder_block,
    "access": access_block,
    "delete": delete_block,
}


def compute(names=None):
    names = names or list(BLOCKS)
    return {name: BLOCKS[name]() for name in names}


# --------------------------------------------------------------------------------------------- Laden, Speichern, Vergleichen
def save(data, path=PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    out = {"version": VERSION}
    out.update(data)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def load(path=PATH):
    return json.loads(path.read_text(encoding="utf-8"))


def differences(a, b, rel=1e-9, path=""):
    """Abweichungen zweier verschachtelter Strukturen: Ganzzahlen, Texte und Schlüssel exakt, Gleitkommazahlen mit relativer Toleranz `rel` (und 1e-12 absolut)."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: fehlt auf einer Seite")
            else:
                out += differences(a[k], b[k], rel, f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: Länge {len(a)} gegen {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += differences(x, y, rel, f"{path}[{i}]")
    elif isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or abs(a - b) > max(rel * max(abs(a), abs(b)), 1e-12):
            out.append(f"{path}: {a} gegen {b}")
    elif a != b:
        out.append(f"{path}: {a!r} gegen {b!r}")
    return out
