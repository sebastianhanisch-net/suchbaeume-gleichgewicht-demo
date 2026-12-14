"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Schwelle der Art und jede im Text genannte Zahl steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Zeilen und Zellen, nicht Seeds. Die Tests setzen die Zahlen so, dass jede Grenze (> 1,15; > 1,5; > 2 %; z < 2; kleiner als) von beiden Seiten getroffen wird."""

import pytest

import sbg_constants as C
import sbg_evaluation as ev
import sbg_exact as X
from sbg_stats import de, de_int


def _row(struktur, height, mean_depth, comps, rot, folgen=1, recolor=None):
    return ev.OrderRow(struktur, C.STRUKTUR_NAMEN[struktur], folgen, height, 0.0, mean_depth, comps, rot, recolor)


def _rows(n, naiv_depth, naiv_height, folgen=1, splay_height=None):
    """Sechs Zeilen: der naive Baum nach Vorgabe, die übrigen mit festen Werten."""
    return [
        _row("naiv", naiv_height, naiv_depth, naiv_depth, 0.0, folgen),
        _row("treap", 9.0, X.random_mean_depth(n), 5.0, 1.9, folgen),
        _row("avl", 4.0, X.optimal_mean_depth(n) + 0.2, 6.0, 0.7, folgen),
        _row("rb", 5.0, X.optimal_mean_depth(n) + 0.3, 7.0, 0.6, folgen, 2.3),
        _row("rb_okasaki", 5.0, X.optimal_mean_depth(n) + 0.3, 7.0, 1.0, folgen),
        _row("splay", n - 1 if splay_height is None else splay_height, 3.0, 1.0, 1.0, folgen),
    ]


# ---------------------------------------------------------------- Experiment 1
def test_order_verdict_path_is_an_error_and_names_height_and_comparisons():
    kind, text = ev.verdict_order(_rows(7, 3.0, 6), "aufsteigend", 7)
    assert kind == "error"
    assert "Reihenfolge „aufsteigend“, n = 7" in text and "Höhe 6 = n − 1" in text and "3,0 Vergleiche je Einfügen" in text and "(n − 1)/2 = 3,0" in text
    assert "AVL: Höhe 4, 6,0 Vergleiche und 0,70 Rotationen je Einfügen" in text
    assert "Splay-Baum wird auch ein Pfad, zahlt aber nur 1,0 Vergleich(e) und 1,0 Rotation(en) je Einfügen" in text


def test_order_verdict_path_without_splay_path_has_no_splay_sentence():
    kind, text = ev.verdict_order(_rows(7, 3.0, 6, splay_height=4), "aufsteigend", 7)
    assert kind == "error" and "Splay" not in text


def test_order_verdict_path_condition_needs_n_above_2():
    kind, _text = ev.verdict_order(_rows(2, 0.5, 1), "aufsteigend", 2)
    assert kind != "error"


def test_order_verdict_threshold_at_1_15_times_the_exact_random_tree():
    n = 100
    ref = X.random_mean_depth(n)
    kind, text = ev.verdict_order(_rows(n, ref * 1.151, 40), "zufällig", n)
    assert kind == "warning" and "1,15-fach" not in text and f"das {de(1.151, 2)}-Fache des Zufallsbaums" in text and f"({de(ref, 2)}, exakt)" in text
    assert f"das {de(ref * 1.151 / X.optimal_mean_depth(n), 2)}-Fache des Optimums" in text
    kind, text = ev.verdict_order(_rows(n, ref * 1.149, 40), "zufällig", n)
    assert kind == "success" and "kein Nachteil des naiven Baums gegenüber dem Zufallsbaum" in text and "Optimum" in text
    assert "nicht an der mittleren Tiefe" not in text and "bringt dafür Höhe" in text and "(naiv: Höhe" in text


def test_order_verdict_names_the_number_of_sequences_only_when_more_than_one():
    n = 100
    ref = X.random_mean_depth(n)
    assert "Mittel über 8 Folgen" in ev.verdict_order(_rows(n, ref, 25, folgen=8), "zufällig", n)[1]
    assert "Mittel über" not in ev.verdict_order(_rows(n, ref, 25, folgen=1), "zufällig", n)[1]


def test_order_reference_values_by_hand():
    r = ev.order_reference(7)
    assert r["optimal_height"] == 2 and r["avl_max_height"] == 3 and r["path_comps"] == 3.0
    assert r["optimal_mean_depth"] == pytest.approx(10 / 7) and r["random_mean_depth"] == pytest.approx(472 / 245)


# ---------------------------------------------------------------- Experiment 2
def _cell(md, height, folgen=100, se=0.5, lo=None, hi=None):
    return {"folgen": folgen, "naiv_mean_depth": md, "naiv_mean_depth_se": se, "naiv_mean_depth_min": md - 1 if lo is None else lo, "naiv_mean_depth_max": md + 1 if hi is None else hi,
            "naiv_height": height, "treap_folgen": 8, "treap_mean_depth": 12.0}


REF2 = {"random": 12.0, "optimal": 8.98, "n": 2000}


def test_disorder_verdict_branches_and_thresholds():
    kind, text = ev.verdict_disorder("Vertauschungen", 0, _cell(999.5, 1999, folgen=1), REF2)
    assert kind == "error" and "ein Pfad, Höhe 1999" in text and "0 Vertauschungen" in text
    kind, text = ev.verdict_disorder("Vertauschungen", 5, _cell(18.1, 500), REF2)             # 1,508-fach
    assert kind == "warning" and "das 1,5-Fache des Zufallsbaums (12,00, exakt)" in text and "5 Vertauschungen, 100 Folge(n)" in text
    kind, _t = ev.verdict_disorder("Vertauschungen", 5, _cell(17.9, 500), REF2)               # 1,49-fach: nicht mehr „zu geordnet“
    assert kind == "info"
    kind, text = ev.verdict_disorder("Vertauschungen", 2000, _cell(12.25, 30), REF2)          # +2,08 %
    assert kind == "info" and "2,1 % über dem Zufallsbaum" in text and "Standardfehler 0,50" in text
    kind, _t = ev.verdict_disorder("Vertauschungen", 2000, _cell(12.23, 30), REF2)            # +1,9 %: unter der Grenze „größer als 2 %“
    assert kind == "success"
    kind, text = ev.verdict_disorder("Blöcke", 2000, _cell(11.88, 30), REF2)                  # −1,0 %
    assert kind == "success" and "1,0 % unter dem Zufallsbaum" in text and "Blöcke der Größe 2000" in text


def test_disorder_verdict_shows_single_sequence_range_only_for_many_sequences():
    text = ev.verdict_disorder("Blöcke", 32, _cell(129.2, 257, lo=113.2, hi=150.8), REF2)[1]
    assert "Einzelfolgen 113,2 bis 150,8" in text
    text = ev.verdict_disorder("Vertauschungen", 0, _cell(999.5, 1999, folgen=1), REF2)[1]
    assert "Einzelfolgen" not in text


# ---------------------------------------------------------------- Experiment 3
def test_exact_verdict_names_ratios_and_compares_height_with_avl_maximum_and_red_black_bound():
    row = {"n": 1000, "e_height": 21.04, "sd_height": 1.91, "random_mean_depth": 10.99, "optimal_mean_depth": 7.99, "ratio_depth0": 1.375, "ratio_comps": 1.333,
           "optimal_height": 9, "avl_max_height": 13, "rb_bound": 18.93}
    kind, text = ev.verdict_exact(row)
    assert kind == "warning"
    assert "n = 1000" in text and "10,99" in text and "7,99" in text and "das 1,38-Fache" in text and "(1,33-fach" in text
    assert "über dem größten AVL-Baum (13) und über der Rot-Schwarz-Schranke 2 log₂(n+1) − 1 (18,93; Schranke aus der Literatur)" in text
    row = dict(row, e_height=12.0, avl_max_height=13, rb_bound=18.0)
    assert "unter dem größten AVL-Baum (13) und unter der Rot-Schwarz-Schranke" in ev.verdict_exact(row)[1]


def test_exact_row_comes_from_the_table_and_the_formulas():
    tables = {"exact": {"n": [10, 100], "e_height": [4.64, 12.29], "sd_height": [0.9, 1.6]}}
    r = ev.exact_row(tables, 100)
    assert r["e_height"] == 12.29 and r["sd_height"] == 1.6 and r["optimal_height"] == 6 and r["avl_max_height"] == 8
    assert r["ratio_depth0"] == pytest.approx(X.random_mean_depth(100) / X.optimal_mean_depth(100))
    assert r["ratio_comps"] == pytest.approx((X.random_mean_depth(100) + 1) / (X.optimal_mean_depth(100) + 1))
    assert r["share_of_alpha"] == pytest.approx(12.29 / 4.60517018598809 / 4.311)


# ---------------------------------------------------------------- Experiment 4
def _acell(opt, avl, splay, rot, se=0.02):
    return {"kind": "zipf", "optimum": opt, "avl": avl, "splay": splay, "splay_se": se, "splay_rot": rot}


def test_access_verdict_branches_by_the_two_units():
    cells = {
        "A": _acell(5.9, 9.1, 8.7, 7.7),       # Vergleiche unter AVL, Vergleiche + Rotationen (16,4) darüber: Info
        "B": _acell(1.95, 9.3, 2.5, 1.5),      # beide unter AVL: Erfolg
        "C": _acell(9.0, 9.3, 12.5, 11.5),     # beide darüber: Warnung
    }
    kind, text = ev.verdict_access("A", cells)
    assert kind == "info"
    assert "Splay 8,70 Vergleiche und 7,70 Rotationen je Zugriff (zusammen 16,40)" in text and "AVL 9,10 Vergleiche und keine Rotation beim Zugriff" in text
    assert "In Vergleichen liegt Splay unter AVL, in Vergleichen + Rotationen über AVL" in text and "Splay ÷ Optimum = 1,47" in text
    assert "Zählung über alle 3 Zellen der Tabelle: Splay unter AVL in 2 (nur Vergleiche) bzw. 1 (Vergleiche + Rotationen)" in text
    kind, text = ev.verdict_access("B", cells)
    assert kind == "success" and "in Vergleichen + Rotationen unter AVL" in text
    kind, text = ev.verdict_access("C", cells)
    assert kind == "warning" and "In Vergleichen liegt Splay über AVL, in Vergleichen + Rotationen über AVL" in text


def test_access_verdict_ties_count_as_not_below():
    cells = {"A": _acell(5.0, 9.0, 9.0, 8.0)}
    assert ev.count_splay_below_avl(cells) == (1, 0, 0)
    assert ev.verdict_access("A", cells)[0] == "warning"


def test_access_numbers_has_both_units():
    a = ev.access_numbers(_acell(5.0, 9.0, 8.0, 7.0))
    assert a["splay_total"] == 15.0 and a["ratio_opt"] == pytest.approx(1.6) and a["opt"] == 5.0


# ---------------------------------------------------------------- Experiment 5
def _dblock(n, m, s, ref, folgen=16, regel="nachfolger"):
    return {"n": n, "folgen": folgen, "marken": [0, n * n * 4], "faktoren": [0, 4], "referenz": ref, "regeln": {regel: {"mean": [ref, m], "se": [0.1, s]}}}


def test_delete_verdict_branches_at_two_standard_errors():
    kind, text = ev.verdict_delete(_dblock(256, 8.68, 0.14, 8.30), "nachfolger")                 # z = 2,71, über
    assert kind == "warning" and "4,6 % über dem Zufallsbaum (z = 2,7; Basis: Zufallsbaum)" in text and "16 Folgen" in text and f"nach 4 n² = {de_int(262144)} Runden" in text
    assert "immer Nachfolger" in text and "8,68 ± 0,14" in text and "exakten Zufallsbaum 8,30" in text
    kind, text = ev.verdict_delete(_dblock(256, 7.22, 0.06, 8.30), "nachfolger")                 # z = −18, unter
    assert kind == "success" and "13,0 % unter dem Zufallsbaum" in text
    kind, text = ev.verdict_delete(_dblock(256, 8.50, 0.14, 8.30), "nachfolger")                 # z = 1,43
    assert kind == "info" and "kein Unterschied nachweisbar (2,4 %, z = 1,4" in text
    kind, _t = ev.verdict_delete(_dblock(256, 8.59, 0.14, 8.30), "nachfolger")                    # z = 2,07: knapp über der Grenze
    assert kind == "warning"
    kind, _t = ev.verdict_delete(_dblock(256, 8.57, 0.14, 8.30), "nachfolger")                    # z = 1,93: knapp darunter
    assert kind == "info"


def test_delete_verdict_for_the_treap_is_a_control_and_not_a_finding():
    kind, text = ev.verdict_delete(_dblock(256, 8.44, 0.14, 8.30, regel="treap"), "treap")
    assert kind == "info" and "per Konstruktion ein Zufallsbaum" in text and "Kontrolle der Messung, kein Messbefund" in text


def test_delete_verdict_with_zero_standard_error_does_not_divide_by_zero():
    assert ev.verdict_delete(_dblock(64, 5.0, 0.0, 5.0), "nachfolger")[0] == "info"


def test_delete_live_has_the_documented_shape():
    live = ev.delete_live("nachfolger", 7)
    assert live["n"] == 64 and live["folgen"] == 4 and live["marken"] == [0, 8192] and set(live["regeln"]) == {"nachfolger"}
    assert len(live["regeln"]["nachfolger"]["mean"]) == 2 and live["referenz"] == X.random_mean_depth(64)
    assert ev.verdict_delete(live, "nachfolger")[0] in ("info", "warning", "success")


# ---------------------------------------------------------------- Monte Carlo, Quicksort, Handbeispiel
def test_monte_carlo_agrees_with_the_exact_mean_depth_within_five_standard_errors():
    mc = ev.mc_trees(200, 100, 1)
    assert mc["trees"] == 100
    assert abs(mc["mean_depth"] - X.random_mean_depth(200)) < 5 * mc["mean_depth_se"]
    assert mc["height_se"] > 0


def test_quicksort_check_returns_equal_comparisons_and_depth_sum():
    q = ev.quicksort_check(300, 4)
    assert q["quicksort"] == q["depth_sum"] and q["n"] == 300 and q["expected"] == pytest.approx(X.random_depth_sum(300))


def test_hand_example_numbers_for_the_keys_1_to_7():
    h = ev.hand_example()
    assert (h["naiv"]["height"], h["naiv"]["depth_sum"], h["naiv"]["comps"]) == (6, 21, 21)
    assert (h["avl"]["height"], h["avl"]["depth_sum"], h["avl"]["rot"]) == (2, 10, 4)
    assert (h["rb"]["height"], h["rb"]["depth_sum"], h["rb"]["rot"], h["rb"]["fall1"]) == (3, 12, 3, 2)
    assert (h["rb_okasaki"]["height"], h["rb_okasaki"]["depth_sum"], h["rb_okasaki"]["recolor"]) == (2, 10, None)
    assert (h["splay"]["height"], h["splay"]["depth_sum"], h["splay"]["comps"], h["splay"]["rot"]) == (6, 21, 6, 6)
    assert h["splay_access_1"] == {"comps": 7, "rot": 6, "height": 4, "depth_sum": 15}
