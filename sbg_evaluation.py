"""Experimente und Verdikte. Jedes Verdikt ist eine reine Funktion (Art, Text) auf Zahlen, nicht auf Seeds: tests/test_verdicts.py prüft jeden Zweig und jede genannte Zahl.

Zähleinheiten in allen Texten benannt: Vergleiche (Knoten auf dem Abstiegsweg; erfolgreiche Suche: Tiefe + 1), Rotationen, Umfärbungen; Tiefe mit Wurzel 0 (wo anders gezählt wird,
steht es dabei). Zählweise der Bäume: Suchbaum aus Einfügereihenfolge; „Zufallsbaum“ = gleichverteilt zufällige Einfügereihenfolge (nicht der rekursive und nicht der gleichverteilte
beschriftete Baum anderer Demos). Die Zahlen der eingefrorenen Tabellen kommen aus data/sbg_tables.json (Erzeuger tools/sbg_make_tables.py)."""

import math
from dataclasses import dataclass

import sbg_constants as C
import sbg_delete as D
import sbg_exact as X
import sbg_orders as O
import sbg_tables as TB
from sbg_rng import SplitMix64
from sbg_stats import de, de_int, mean, se
from sbg_trees import Built, build

PFAD_SCHWELLE = 0.999     # Höhe >= n - 1 heißt Pfad
NAHE_ZUFALL = 1.15        # mittlere Tiefe höchstens das 1,15-Fache des exakten Zufallsbaums: „ohne Nachteil gegenüber dem Zufallsbaum“


# --------------------------------------------------------------------------------------------- Handbeispiel (live aus dem Code)
def hand_example():
    """Aufsteigend eingefügte Schlüssel 1 bis 7 in jeder Struktur (von Hand nachrechenbar, tests/test_hand.py): Höhe, Tiefensumme, Vergleiche, Rotationen; Splay zusätzlich der Zugriff auf 1."""
    out = {}
    for s in ("naiv", "avl", "rb", "rb_okasaki", "splay"):
        base = "rb" if s == "rb_okasaki" else s
        b = build(base, list(range(1, 8)), None, "Okasaki" if s == "rb_okasaki" else "Lehrbuch")
        out[s] = {"height": b.height, "depth_sum": b.depth_sum, "comps": b.comps, "rot": b.rot, "recolor": b.recolor, "fall1": getattr(b.tree, "fall1", None)}
    splay = build("splay", list(range(1, 8))).tree
    rot0 = splay.rot
    comps = splay.access(1)
    total, height, _n = splay.depth_stats()
    out["splay_access_1"] = {"comps": comps, "rot": splay.rot - rot0, "height": height, "depth_sum": total}
    return out


# --------------------------------------------------------------------------------------------- Experiment 1: Reihenfolge
@dataclass(frozen=True)
class OrderRow:
    struktur: str
    label: str
    folgen: int
    height: float
    height_se: float
    mean_depth: float
    comps: float
    rot: float
    recolor: float | None


def order_reference(n):
    """Vergleichsgrößen bei n Schlüsseln (Tiefe Wurzel 0, Höhe in Kanten)."""
    return {
        "optimal_height": X.optimal_height(n),
        "optimal_mean_depth": X.optimal_mean_depth(n),
        "random_mean_depth": X.random_mean_depth(n),
        "avl_max_height": X.avl_max_height(n),
        "path_comps": (n - 1) / 2.0,
    }


def order_rows(reihenfolge, n, seed):
    """Alle sechs Strukturen bei derselben Reihenfolge und demselben n (live). Folgen: 8 bei zufälligen Reihenfolgen, sonst 1; der Zufalls-Seed wirkt auf die Folgen und die Prioritäten."""
    folgen = TB.folgen_fuer(reihenfolge, live=True)
    rows = []
    for s in C.STRUKTUREN_UI:
        cell = TB.order_cell(s, reihenfolge, n, folgen, seed_order=C.SEED_ORDER + 1000 * seed, seed_prio=C.SEED_PRIO + 1000 * seed)
        rows.append(OrderRow(s, C.STRUKTUR_NAMEN[s], cell["folgen"], cell["height"], cell["height_se"], cell["mean_depth"], cell["comps"], cell["rot"], cell["recolor"]))
    return rows


def example_build(struktur, reihenfolge, n, seed) -> Built:
    """Der Baum der ersten Folge (zum Zeichnen, n <= 31) für die gewählte Struktur."""
    base = "rb" if struktur == "rb_okasaki" else struktur
    folge = O.reihenfolge(reihenfolge, n, SplitMix64(C.SEED_ORDER + 1000 * seed))
    return build(base, folge, SplitMix64(C.SEED_PRIO + 1000 * seed), "Okasaki" if struktur == "rb_okasaki" else "Lehrbuch")


def verdict_order(rows, reihenfolge, n):
    """Verdikt Experiment 1 aus den sechs Zeilen: Pfad / deutlich über dem Zufallsbaum / ohne Nachteil. Nennt Zähler und Nenner."""
    by = {r.struktur: r for r in rows}
    naiv, avl, splay, treap = by["naiv"], by["avl"], by["splay"], by["treap"]
    ref = order_reference(n)
    mittel = f" (Mittel über {naiv.folgen} Folgen)" if naiv.folgen > 1 else ""
    if naiv.height >= n - 1 - 1e-9 and n > 2:
        text = (
            f"Reihenfolge „{reihenfolge}“, n = {n}: der naive Baum wird ein Pfad, Höhe {int(naiv.height)} = n − 1, und braucht {de(naiv.comps, 1)} Vergleiche je Einfügen "
            f"(Summe der Tiefen ÷ n; der Pfad hat (n − 1)/2 = {de(ref['path_comps'], 1)}). AVL: Höhe {de(avl.height, 0)}, {de(avl.comps, 1)} Vergleiche und {de(avl.rot, 2)} Rotationen je Einfügen."
        )
        if splay.height >= n - 1 - 1e-9:
            text += f" Der Splay-Baum wird auch ein Pfad, zahlt aber nur {de(splay.comps, 1)} Vergleich(e) und {de(splay.rot, 1)} Rotation(en) je Einfügen."
        return "error", text
    verh = naiv.mean_depth / ref["random_mean_depth"] if ref["random_mean_depth"] > 0 else 1.0
    if verh > NAHE_ZUFALL:
        return "warning", (
            f"Reihenfolge „{reihenfolge}“, n = {n}{mittel}: der naive Baum hat die mittlere Tiefe {de(naiv.mean_depth, 2)} (Wurzel 0), das {de(verh, 2)}-Fache des Zufallsbaums "
            f"({de(ref['random_mean_depth'], 2)}, exakt) und das {de(naiv.mean_depth / ref['optimal_mean_depth'], 2)}-Fache des Optimums ({de(ref['optimal_mean_depth'], 2)}); "
            f"Höhe {de(naiv.height, 1)}. AVL: mittlere Tiefe {de(avl.mean_depth, 2)}, Höhe {de(avl.height, 0)}, {de(avl.rot, 2)} Rotationen je Einfügen."
        )
    return "success", (
        f"Reihenfolge „{reihenfolge}“, n = {n}{mittel}: kein Nachteil des naiven Baums gegenüber dem Zufallsbaum. Mittlere Tiefe {de(naiv.mean_depth, 2)} (Wurzel 0; Zufallsbaum exakt "
        f"{de(ref['random_mean_depth'], 2)}, Optimum {de(ref['optimal_mean_depth'], 2)}), Höhe {de(naiv.height, 1)} gegen Treap {de(treap.height, 1)} und AVL {de(avl.height, 1)}. "
        f"Der Treap ändert die mittlere Tiefe nicht ({de(treap.mean_depth, 2)}); die Gleichgewichtsregel kostet {de(avl.rot, 2)} Rotationen je Einfügen (AVL) und bringt dafür Höhe {de(avl.height, 1)} und mittlere Tiefe {de(avl.mean_depth, 2)} "
        f"(naiv: Höhe {de(naiv.height, 1)}, mittlere Tiefe {de(naiv.mean_depth, 2)}); ob sich das lohnt, zeigen beide Größen (Tabelle)."
    )


# --------------------------------------------------------------------------------------------- Experiment 2: wie viel Zufall
def disorder_reference(tables):
    d = tables["disorder"]
    return {"random": d["random_mean_depth"], "optimal": d["optimal_mean_depth"], "n": d["n"]}


def verdict_disorder(modus, wert, cell, ref):
    """Verdikt Experiment 2: naiver Baum bei aufsteigender Folge mit `wert` Vertauschungen bzw. Blockgröße `wert` gegen den exakten Zufallsbaum (Basis: Zufallsbaum)."""
    n = ref["n"]
    md, rnd = cell["naiv_mean_depth"], ref["random"]
    verh = md / rnd
    prozent = (verh - 1.0) * 100.0
    was = f"{wert} Vertauschungen" if modus == "Vertauschungen" else f"Blöcke der Größe {wert}"
    kopf = f"n = {n}, aufsteigende Folge mit {was}, {cell['folgen']} Folge(n): mittlere Tiefe {de(md, 2)} (Wurzel 0"
    if cell["folgen"] > 1:
        kopf += f"; Standardfehler {de(cell['naiv_mean_depth_se'], 2)}, Einzelfolgen {de(cell['naiv_mean_depth_min'], 1)} bis {de(cell['naiv_mean_depth_max'], 1)}"
    kopf += ")"
    if cell["naiv_height"] >= n - 1 - 1e-9:
        return "error", f"{kopf}: ein Pfad, Höhe {n - 1}; der Zufallsbaum hat {de(rnd, 2)}."
    if verh > 1.5:
        return "warning", f"{kopf}: das {de(verh, 1)}-Fache des Zufallsbaums ({de(rnd, 2)}, exakt). Die Folge ist noch zu geordnet."
    if prozent > 2.0:
        return "info", f"{kopf}: {de(prozent, 1)} % über dem Zufallsbaum ({de(rnd, 2)}, exakt; Basis: Zufallsbaum); fast zufällig, aber noch nicht gleich."
    return "success", f"{kopf}: {de(abs(prozent), 1)} % {'über' if prozent >= 0 else 'unter'} dem Zufallsbaum ({de(rnd, 2)}, exakt; Basis: Zufallsbaum): praktisch ein Zufallsbaum."


# --------------------------------------------------------------------------------------------- Experiment 3: Zufallsbaum exakt
def exact_row(tables, n):
    """Exakte Größen für ein n aus der Tabelle (Höhe, Streuung) und aus den Formeln (mittlere Tiefe, Vergleichsgrößen)."""
    ex = tables["exact"]
    i = ex["n"].index(n)
    e, sd = ex["e_height"][i], ex["sd_height"][i]
    rnd = X.random_mean_depth(n)
    opt = X.optimal_mean_depth(n)
    return {
        "n": n, "e_height": e, "sd_height": sd, "random_mean_depth": rnd, "optimal_mean_depth": opt,
        "ratio_depth0": rnd / opt, "ratio_comps": (rnd + 1.0) / (opt + 1.0),
        "optimal_height": X.optimal_height(n), "avl_max_height": X.avl_max_height(n), "rb_bound": X.rb_height_bound(n),
        "height_over_ln_n": e / math.log(n), "share_of_alpha": e / math.log(n) / C.LITERATUR_ALPHA,
        "log2_n": math.log2(n),
    }


def verdict_exact(row):
    """Verdikt Experiment 3: mittlere Tiefe gut (Verhältnis zum Optimum), Höhe schlecht (gegen optimale Höhe, größten AVL-Baum, Rot-Schwarz-Schranke)."""
    n = row["n"]
    avl = "über" if row["e_height"] > row["avl_max_height"] else "unter"
    rb = "über" if row["e_height"] > row["rb_bound"] else "unter"
    return "warning", (
        f"n = {n}: mittlere Tiefe des Zufallsbaums {de(row['random_mean_depth'], 2)} (Wurzel 0) gegen optimal {de(row['optimal_mean_depth'], 2)}: das {de(row['ratio_depth0'], 2)}-Fache "
        f"({de(row['ratio_comps'], 2)}-fach, wenn man Vergleiche je erfolgreicher Suche zählt, Tiefe + 1; Grenzwert beider 2 ln 2 = 1,39). Die erwartete Höhe ist {de(row['e_height'], 2)} "
        f"(Streuung {de(row['sd_height'], 2)}) gegen optimal {row['optimal_height']}: {avl} dem größten AVL-Baum ({row['avl_max_height']}) und {rb} der Rot-Schwarz-Schranke 2 log₂(n+1) − 1 "
        f"({de(row['rb_bound'], 2)}; Schranke aus der Literatur)."
    )


def mc_trees(n, trees, seed):
    """Monte Carlo (zweites Verfahren): `trees` zufällige Einfügefolgen, naive Tiefen über den Cartesian Tree. Rückgabe: Mittel und SE der Höhe und der mittleren Tiefe."""
    hs, mds = [], []
    for r in range(trees):
        total, h = TB.naive_depths(O.permutation(n, SplitMix64(C.SEED_ORDER + 5_000_000 + 1000 * seed + r)))
        hs.append(h)
        mds.append(total / n)
    return {"trees": trees, "height": mean(hs), "height_se": se(hs), "mean_depth": mean(mds), "mean_depth_se": se(mds)}


def quicksort_check(n, seed):
    """Quicksort (erstes Element als Pivot) auf einer zufälligen Folge: Vergleiche und Tiefensumme des Suchbaums derselben Folge (gleiche Zahl) und der Erwartungswert 2 (n + 1) H_n − 4 n."""
    folge = O.permutation(n, SplitMix64(C.SEED_ORDER + 7_000_000 + seed))
    q = X.quicksort_comparisons(folge)
    total, _h = TB.naive_depths(folge)
    return {"n": n, "quicksort": q, "depth_sum": total, "expected": X.random_depth_sum(n)}


# --------------------------------------------------------------------------------------------- Experiment 4: Zugriffsmuster
def access_numbers(cell):
    """Zahlen einer Zelle in zwei Einheiten: Vergleiche je Zugriff und Vergleiche + Rotationen je Zugriff. AVL und der statisch optimale Baum drehen beim Zugriff nichts."""
    return {
        "opt": cell["optimum"], "avl": cell["avl"], "splay": cell["splay"], "splay_se": cell["splay_se"], "splay_rot": cell["splay_rot"],
        "splay_total": cell["splay"] + cell["splay_rot"], "ratio_opt": cell["splay"] / cell["optimum"],
    }


def count_splay_below_avl(cells):
    """Zählung über die Zellen: in wie vielen liegt Splay unter AVL, in Vergleichen und in Vergleichen + Rotationen. Rückgabe (Zellen, nur Vergleiche, Vergleiche + Rotationen)."""
    total = len(cells)
    a = sum(1 for c in cells.values() if c["splay"] < c["avl"])
    b = sum(1 for c in cells.values() if c["splay"] + c["splay_rot"] < c["avl"])
    return total, a, b


def verdict_access(label, cells):
    """Verdikt Experiment 4: die gewählte Zelle in beiden Einheiten, dazu die Zählung über alle Zellen."""
    c = cells[label]
    a = access_numbers(c)
    total, below_c, below_ct = count_splay_below_avl(cells)
    teil1 = (
        f"{label}, n = {C.ACCESS_N}: Splay {de(a['splay'], 2)} Vergleiche und {de(a['splay_rot'], 2)} Rotationen je Zugriff (zusammen {de(a['splay_total'], 2)}), AVL {de(a['avl'], 2)} Vergleiche "
        f"und keine Rotation beim Zugriff, statisch optimal {de(a['opt'], 2)} Vergleiche. In Vergleichen liegt Splay {'unter' if a['splay'] < a['avl'] else 'über'} AVL, "
        f"in Vergleichen + Rotationen {'unter' if a['splay_total'] < a['avl'] else 'über'} AVL; Splay ÷ Optimum = {de(a['ratio_opt'], 2)} (Vergleiche)."
    )
    teil2 = (
        f" Zählung über alle {total} Zellen der Tabelle: Splay unter AVL in {below_c} (nur Vergleiche) bzw. {below_ct} (Vergleiche + Rotationen). "
        "Das Optimum kennt die Häufigkeiten (bei zeitlicher Nähe die der ganzen Folge, nicht ihre Reihenfolge); Splay lernt sie beim Zugreifen."
    )
    kind = "success" if a["splay_total"] < a["avl"] else ("info" if a["splay"] < a["avl"] else "warning")
    return kind, teil1 + teil2


# --------------------------------------------------------------------------------------------- Experiment 5: Löschen
def delete_final(block, regel):
    """Mittlere Tiefe nach der letzten Marke: (Mittel, SE, Runden, Folgen, Referenz)."""
    r = block["regeln"][regel]
    return r["mean"][-1], r["se"][-1], block["marken"][-1], block["folgen"], block["referenz"]


def verdict_delete(block, regel):
    """Verdikt Experiment 5: Abstand zum exakten Zufallsbaum in Standardfehlern und Prozent (Basis: Zufallsbaum); Band und Folgenzahl stehen im Text."""
    m, s, runden, folgen, ref = delete_final(block, regel)
    n = block["n"]
    z = (m - ref) / s if s > 0 else 0.0
    prozent = (m / ref - 1.0) * 100.0
    faktor = runden / (n * n)
    kopf = (
        f"n = {n}, Regel „{D.REGEL_NAMEN[regel]}“, nach {de(faktor, 0 if faktor == int(faktor) else 2)} n² = {de_int(runden)} Runden, {folgen} Folgen: mittlere Tiefe {de(m, 2)} ± {de(s, 2)} (Wurzel 0) "
        f"gegen den exakten Zufallsbaum {de(ref, 2)}"
    )
    if regel == "treap":
        return "info", f"{kopf}: {de(prozent, 1)} % (Basis: Zufallsbaum), z = {de(z, 1)}. Der Treap bleibt per Konstruktion ein Zufallsbaum (Form hängt nur von den Prioritäten ab): Kontrolle der Messung, kein Messbefund."
    if abs(z) < 2.0:
        return "info", f"{kopf}: kein Unterschied nachweisbar ({de(prozent, 1)} %, z = {de(z, 1)}; bei {folgen} Folgen und diesen Runden, Basis: Zufallsbaum)."
    if m > ref:
        return "warning", f"{kopf}: {de(prozent, 1)} % über dem Zufallsbaum (z = {de(z, 1)}; Basis: Zufallsbaum): das Löschen verändert die Verteilung."
    return "success", f"{kopf}: {de(abs(prozent), 1)} % unter dem Zufallsbaum (z = {de(z, 1)}; Basis: Zufallsbaum): flacher als der Zufallsbaum."


def delete_live(regel, seed, n=C.DELETE_LIVE_N, folgen=C.DELETE_LIVE_FOLGEN, faktor=C.DELETE_LIVE_FAKTOR):
    """Live-Probe (n = 64, wenige Folgen): gleicher Aufbau wie die eingefrorene Tabelle, mit eigenen Zufalls-Seeds."""
    marken = [0, faktor * n * n]
    runs = [D.verlauf(regel, n, marken, C.SEED_DELETE + 9_000_000 + 1000 * seed + r) for r in range(folgen)]
    return {
        "n": n, "folgen": folgen, "marken": marken, "referenz": D.referenz(n), "regeln": {regel: {"mean": [mean([r[i] for r in runs]) for i in range(2)], "se": [se([r[i] for r in runs]) for i in range(2)]}},
    }
