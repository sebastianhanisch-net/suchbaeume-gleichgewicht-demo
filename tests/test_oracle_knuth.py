"""Orakel des Knuth-DP: Aufzählung aller Suchbaumformen, ein DP ohne Wurzelmonotonie, Handwerte des Besitzers der Einheit (Stück B5)."""

from fractions import Fraction

import pytest

import reference_trees as REF
import sbg_knuth as K
from sbg_rng import SplitMix64

W6 = [Fraction(w, 20) for w in (1, 1, 1, 3, 6, 8)]


def test_handwerte_aus_b5_optimum_39_zwanzigstel_und_vollstaendiger_baum_51_zwanzigstel():
    """Gewichte (1, 1, 1, 3, 6, 8)/20, Kosten = erwartete besuchte Knoten (Wurzel = 1). Die Regeln „gewicht“ (2) und „gierig“ (43/20) gehören zu B5 und stehen hier nicht."""
    kosten, _root, _steps = K.knuth_dp(W6)
    assert kosten == Fraction(39, 20)
    voll = K.cost_of_tree(W6, K.tree_by_chooser(6, K.chooser_voll(W6, K.prefix_sums(W6))))
    assert voll == Fraction(51, 20)
    assert K.optimal_cost(W6) == Fraction(39, 20)
    assert K.cost_of_tree(W6, K.optimal_nodes(W6)) == Fraction(39, 20)


def test_hand_example_n3_probabilities_05_03_02():
    """Plan: p = (0,5; 0,3; 0,2), Kosten der fünf Formen 1,7 / 1,7 / 1,8 / 2,1 / 2,3: das Optimum ist 1,7."""
    p = [Fraction(5, 10), Fraction(3, 10), Fraction(2, 10)]
    assert K.optimal_cost(p) == Fraction(17, 10) == REF.opt_enum(p)
    formen = sorted(sum(wi * (d + 1) for wi, d in zip(p, f)) for f in REF.alle_formen(0, 3))
    assert formen == [Fraction(17, 10), Fraction(17, 10), Fraction(18, 10), Fraction(21, 10), Fraction(23, 10)]


def test_uniform_weights_n7_give_17_over_7_for_the_full_tree():
    p = [Fraction(1, 7)] * 7
    assert K.optimal_cost(p) == Fraction(17, 7) == REF.opt_enum(p)


def test_dp_equals_enumeration_of_all_shapes_on_random_exact_weights():
    rng = SplitMix64(11)
    for versuch in range(60):
        n = 1 + rng.below(8)
        w = [1 + rng.below(9) for _ in range(n)]
        s = sum(w)
        p = [Fraction(x, s) for x in w]
        assert K.optimal_cost(p) == REF.opt_enum(p), versuch


def _dp_ohne_monotonie(p):
    """Kubisches DP über alle Wurzeln; Gleitkomma-Reihenfolge wie in sbg_knuth: best + (pre[j] − pre[i−1])."""
    n = len(p)
    pre = [0.0]
    for x in p:
        pre.append(pre[-1] + x)
    e = [[0.0] * (n + 2) for _ in range(n + 2)]
    for i in range(1, n + 1):
        e[i][i] = p[i - 1]
    for length in range(2, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            best = min(e[i][r - 1] + e[r + 1][j] for r in range(i, j + 1))
            e[i][j] = best + (pre[j] - pre[i - 1])
    return e[1][n]


def test_float_order_of_operations_is_the_documented_one_and_equals_the_cubic_dp_bit_for_bit():
    rng = SplitMix64(12)
    for versuch in range(60):
        n = 1 + rng.below(14)
        w = [rng.random() + 0.01 for _ in range(n)]
        s = 0.0
        for x in w:
            s += x
        p = [x / s for x in w]
        assert K.knuth_dp(p)[0] == _dp_ohne_monotonie(p), versuch


def test_root_ties_prefer_the_smallest_root_and_ties_change_the_step_count_not_the_cost():
    p = [Fraction(1, 4)] * 4
    cost, root, steps = K.knuth_dp(p)
    assert cost == REF.opt_enum(p) and root[1][4] == 2 and steps > 0   # vier gleiche Gewichte: Wurzel 2 (kleinste von 2 und 3)


def test_prefix_sums_and_tree_construction_by_a_chooser():
    assert K.prefix_sums([1, 2, 3]) == [0, 1, 3, 6]
    nodes = K.tree_by_chooser(7, lambda i, j: (i + j) // 2)
    assert sorted(n[0] for n in nodes) == list(range(7))
    assert sorted(n[1] for n in nodes) == [1, 2, 2, 3, 3, 3, 3]          # Wurzel = 1
    assert K.tree_by_chooser(0, lambda i, j: i) == []


def test_edge_cases_one_key_and_empty_input():
    assert K.optimal_cost([Fraction(1)]) == 1
    cost, root, steps = K.knuth_dp([1.0])
    assert cost == 1.0 and root[1][1] == 1 and steps == 0
    with pytest.raises(ValueError):
        K.knuth_dp([])
