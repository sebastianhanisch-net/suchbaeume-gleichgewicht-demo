"""Orakel der exakten Größen des Zufallsbaums: Aufzählung aller Reihenfolgen (n <= 8), Rekursion in Brüchen, Dynamische Programmierung über alle Formen; Handwerte aus dem Plan."""

import itertools
import math
from fractions import Fraction

import pytest

import reference_trees as REF
import sbg_exact as X


def _enumerate(n):
    """Höhen und Tiefensummen der Suchbäume aller n! Einfügereihenfolgen."""
    hs, ds = [], []
    for pm in itertools.permutations(range(n)):
        t = REF.bst_build(pm)
        hs.append(REF.hoehe(t))
        ds.append(REF.tiefensumme(t))
    return hs, ds


def test_expected_height_by_enumeration_equals_the_recursion_and_the_hand_values():
    hand = {1: Fraction(0), 2: Fraction(1), 3: Fraction(5, 3), 4: Fraction(7, 3), 5: Fraction(14, 5), 6: Fraction(49, 15)}
    for n in range(1, 9):
        hs, _ds = _enumerate(n)
        pmf = X.height_pmf_exact(n)
        erwartet = sum(h * p for h, p in enumerate(pmf))
        assert Fraction(sum(hs), len(hs)) == erwartet
        if n in hand:
            assert erwartet == hand[n]
        verteilung = {h: Fraction(hs.count(h), len(hs)) for h in set(hs)}
        assert {h: p for h, p in enumerate(pmf) if p} == verteilung
    assert 4.017 < float(sum(h * p for h, p in enumerate(X.height_pmf_exact(8)))) < 4.0175


def test_float_height_distribution_equals_the_exact_fractions():
    for n in (1, 2, 3, 7, 12, 25):
        exakt = X.height_pmf_exact(n)
        gleit = X.height_pmf(n)
        assert abs(sum(gleit) - 1.0) < 1e-9
        for h, p in enumerate(exakt):
            if h < len(gleit):
                assert gleit[h] == pytest.approx(float(p), abs=1e-12)
            else:
                assert float(p) < 1e-9                       # die Gleitkommafassung bricht ab, wenn der Rest unter 1e-10 liegt


def test_moments_equal_the_exact_distribution_for_all_n_up_to_25():
    e, sd = X.height_moments(25)
    for n in range(1, 26):
        pmf = X.height_pmf_exact(n)
        mu = sum(h * p for h, p in enumerate(pmf))
        var = sum(h * h * p for h, p in enumerate(pmf)) - mu * mu
        assert e[n] == pytest.approx(float(mu), abs=1e-9)
        assert sd[n] == pytest.approx(math.sqrt(float(var)), abs=2e-6)      # Wurzel aus FFT-Rauschen (1e-13) bei Varianz 0: bis 1e-6


def test_moments_of_the_plan_hand_numbers_for_large_n():
    e, sd = X.height_moments(100_000)
    assert (e[100], e[1000], e[10_000], e[100_000]) == pytest.approx((12.2858, 21.0395, 30.2166, 39.6016), abs=1e-3)
    # Die Streuung hängt bei großem n an der Rundung der FFT-Faltung und weicht je Plattform in der dritten Stelle ab
    # (n = 100.000: Windows 2,1788, Linux 2,1777; README nennt 2,18): Toleranz 3e-3, nicht 1e-3.
    assert (sd[100], sd[1000], sd[10_000], sd[100_000]) == pytest.approx((1.5881, 1.9148, 2.0798, 2.1788), abs=3e-3)


def test_depth_sum_formula_equals_enumeration_and_the_recursion():
    for n in range(1, 9):
        _hs, ds = _enumerate(n)
        assert Fraction(sum(ds), len(ds)) == X.random_depth_sum_exact(n) == 2 * (n + 1) * REF.harmonic(n) - 4 * n
        assert X.random_depth_sum(n) == pytest.approx(float(X.random_depth_sum_exact(n)), rel=1e-12)
    rec = [Fraction(0)]
    for n in range(1, 61):
        rec.append(n - 1 + Fraction(2, n) * sum(rec[:n]))
        assert rec[n] == X.random_depth_sum_exact(n)
    assert X.random_depth_sum_exact(3) == Fraction(16, 6) and Fraction(8, 9) == X.random_depth_sum_exact(3) / 3
    assert X.random_depth_sum_exact(7) / 7 == Fraction(472, 245)


def test_optimal_depth_sum_equals_the_dynamic_program_over_all_shapes():
    opt = {0: 0}
    for n in range(1, 60):
        opt[n] = min(opt[a] + opt[n - 1 - a] + (n - 1) for a in range(n))
        assert X.optimal_depth_sum(n) == opt[n]
        assert X.optimal_mean_depth(n) == opt[n] / n
    assert X.optimal_depth_sum(7) == 10 and X.optimal_height(7) == 2 and X.optimal_height(8) == 3 and X.optimal_height(1) == 0


def test_optimal_height_is_the_smallest_height_of_any_binary_tree():
    for n in range(1, 40):
        formen = REF.alle_formen(0, n) if n <= 9 else None
        if formen is not None:
            assert min(max(f) for f in formen) == X.optimal_height(n)
        assert 2 ** (X.optimal_height(n) + 1) - 1 >= n > 2 ** X.optimal_height(n) - 1


def test_avl_height_bound_and_minimum_node_counts_by_hand():
    assert [X.avl_min_nodes(h) for h in range(7)] == [1, 2, 4, 7, 12, 20, 33]
    assert (X.avl_max_height(100), X.avl_max_height(1000), X.avl_max_height(10_000), X.avl_max_height(100_000), X.avl_max_height(131_072)) == (8, 13, 17, 22, 23)
    assert X.avl_max_height(1) == 0 and X.avl_max_height(2) == 1 and X.avl_max_height(3) == 1 and X.avl_max_height(4) == 2


def test_red_black_height_bound_formula_and_the_ratio_to_the_optimum_in_both_zero_points():
    assert X.rb_height_bound(7) == pytest.approx(2 * math.log2(8) - 1) == pytest.approx(5.0)
    for n, (lo, hi) in {100: (1.34, 1.36), 1000: (1.37, 1.38), 10_000: (1.37, 1.38), 100_000: (1.37, 1.39), 131_072: (1.38, 1.39)}.items():
        assert lo < X.random_mean_depth(n) / X.optimal_mean_depth(n) < hi, n                   # Tiefe, Wurzel = 0
    for n in (100, 1000, 131_072):
        r = (X.random_mean_depth(n) + 1) / (X.optimal_mean_depth(n) + 1)                      # Vergleiche = Tiefe + 1
        assert 1.29 <= round(r, 2) <= 1.36, n             # n = 100: 1,29; n = 131 072: 1,36 (Plan nannte 1,29 bis 1,35: die obere Grenze gilt bis n = 100 000)
    assert abs(2 * math.log(2) - 1.3863) < 1e-4


def test_quicksort_comparisons_equal_the_depth_sum_and_the_expectation():
    from sbg_rng import SplitMix64
    import sbg_orders as O

    for seed in range(40):
        folge = O.permutation(1 + seed * 3, SplitMix64(seed))
        assert X.quicksort_comparisons(folge) == REF.quicksort_vergleiche(folge) == REF.tiefensumme(REF.bst_build(folge))
    assert X.quicksort_comparisons([3, 1, 4, 2, 5]) == 6
    for n in range(1, 8):
        mean = Fraction(sum(X.quicksort_comparisons(list(pm)) for pm in itertools.permutations(range(n))), math.factorial(n))
        assert mean == 2 * (n + 1) * REF.harmonic(n) - 4 * n
    assert 2 * 5 * REF.harmonic(4) - 16 == Fraction(29, 6)


def test_edge_cases_of_the_exact_functions():
    assert X.random_depth_sum(0) == 0.0 and X.random_depth_sum(1) == 0.0 and X.random_mean_depth(1) == 0.0
    with pytest.raises(ValueError):
        X.height_pmf(0)
    with pytest.raises(ValueError):
        X.height_moments(0)
    assert X.height_pmf(1) == [1.0]
    assert X.height_pmf_exact(2) == [Fraction(0), Fraction(1)]
