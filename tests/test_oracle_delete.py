"""Orakel des Löschens: Hibbard gegen die Tupelfassung, Treap-Löschen gegen die Definition (Cartesian Tree der übrigen Prioritäten), Handbeispiel, Zweige der Regeln."""

import pytest

import reference_trees as REF
import sbg_constants as C
import sbg_delete as D
import sbg_exact as X
import sbg_orders as O
import sbg_tables as TB
import sbg_trees as T
from sbg_rng import SplitMix64


def _perm(n, seed):
    return O.permutation(n, SplitMix64(seed))


def test_hand_example_deleting_the_root_of_the_perfect_tree_with_seven_keys():
    perfekt = [4, 2, 6, 1, 3, 5, 7]
    for modus, erwartet in (
        ("nachfolger", (5, (2, (1, None, None), (3, None, None)), (6, None, (7, None, None)))),
        ("vorgaenger", (3, (2, (1, None, None), None), (6, (5, None, None), (7, None, None)))),
    ):
        t = T.NaiveTree()
        for k in perfekt:
            t.insert(k)
        t.delete(4, modus)
        assert t.shape() == erwartet and t.n == 6 and t.depth_stats()[0] == 8
        assert t.links_ok() and t.order_ok()


def test_naive_delete_equals_the_tuple_version_for_both_fixed_rules():
    for seed in range(120):
        n = 2 + seed % 40
        ks = _perm(n, seed)
        for regel, modus in (("nachfolger", "succ"), ("vorgaenger", "pred")):
            t = T.NaiveTree()
            ref = None
            for k in ks:
                t.insert(k)
                ref = REF.bst_ins(ref, k)
            for k in _perm(n, 500 + seed)[: n // 2 + 1]:
                t.delete(k, regel)
                ref = REF.bst_del(ref, k, modus)
                assert t.shape() == ref
            assert t.links_ok() and t.order_ok() and t.n == len(REF.inorder(ref))


def test_coin_flip_rule_uses_both_neighbours_and_differs_from_the_fixed_rules_on_some_instance():
    verschieden_von_nf = verschieden_von_vg = 0
    for seed in range(40):
        n = 30
        ks = _perm(n, seed)
        formen = {}
        for regel in ("nachfolger", "vorgaenger", "muenzwurf"):
            t = T.NaiveTree()
            for k in ks:
                t.insert(k)
            rng = SplitMix64(seed)
            for k in _perm(n, 900 + seed)[:15]:
                t.delete(k, regel, rng)
            formen[regel] = t.shape()
        verschieden_von_nf += formen["muenzwurf"] != formen["nachfolger"]
        verschieden_von_vg += formen["muenzwurf"] != formen["vorgaenger"]
    assert verschieden_von_nf > 0 and verschieden_von_vg > 0       # beide Zweige der Münzwurf-Regel kommen vor


def test_unknown_delete_rule_and_missing_key_are_rejected():
    t = T.NaiveTree()
    for k in (2, 1, 3):
        t.insert(k)
    with pytest.raises(ValueError):
        t.delete(2, "zufall")
    with pytest.raises(KeyError):
        t.delete(9, "nachfolger")


def test_treap_delete_gives_the_cartesian_tree_of_the_remaining_priorities():
    for seed in range(100):
        n = 2 + seed % 40
        prios = _perm(n, 1000 + seed)
        t = T.Treap()
        for k in _perm(n, seed):
            t.insert(k, prios[k])
        rest = set(range(n))
        for k in _perm(n, 300 + seed)[: n // 2 + 1]:
            t.delete(k)
            rest.discard(k)
            assert t.shape() == REF.bst_build(sorted(rest, key=lambda x: prios[x]))
            assert t.heap_ok() and t.links_ok() and t.n == len(rest)


def test_a_round_keeps_the_number_of_keys_and_the_alive_list_matches_the_tree():
    for regel in D.REGELN:
        tree, alive, rng = D.start(regel, 40, 5)
        for _ in range(300):
            D.runde(tree, alive, rng, regel)
        assert tree.n == 40 and len(alive) == 40 and sorted(alive) == tree.inorder()
        assert tree.links_ok() and tree.order_ok()


def test_verlauf_is_deterministic_starts_at_the_marks_and_depends_on_the_seed():
    a = D.verlauf("nachfolger", 32, [0, 100, 400], 31_000_000)
    assert a == D.verlauf("nachfolger", 32, [0, 100, 400], 31_000_000)
    assert a[0] == D.verlauf("nachfolger", 32, [0], 31_000_000)[0]
    assert a != D.verlauf("nachfolger", 32, [0, 100, 400], 31_000_001)
    assert D.verlauf("nachfolger", 32, [0, 100], 31_000_000) == a[:2]          # Präfix gleich: kürzere Markenliste gibt dieselben Werte


def test_the_three_rules_differ_on_at_least_one_run_and_the_treap_start_is_a_random_tree():
    ergebnisse = {r: [D.verlauf(r, 64, [0, 4096], C.SEED_DELETE + k)[1] for k in range(6)] for r in D.REGELN}
    assert ergebnisse["nachfolger"] != ergebnisse["muenzwurf"] and ergebnisse["nachfolger"] != ergebnisse["treap"] and ergebnisse["muenzwurf"] != ergebnisse["treap"]
    start = [D.verlauf("treap", 64, [0], C.SEED_DELETE + k)[0] for k in range(30)]
    assert sum(start) / 30 == pytest.approx(X.random_mean_depth(64), abs=0.4)


def test_reference_is_the_exact_random_tree_mean_depth():
    for n in (64, 128, 256, 512):
        assert D.referenz(n) == X.random_mean_depth(n)
    assert 5.6 < D.referenz(64) < 5.7


def test_frozen_delete_table_starts_with_the_recomputed_values_for_n_64():
    """Die ersten vier Marken (0; 0,25; 1 und 2 n²) des eingefrorenen Blocks n = 64 werden vollständig neu gerechnet (40 Folgen, 3 Regeln); die langen Läufe prüft `tools/sbg_make_tables.py --check`."""
    block = TB.load()["delete"]["64"]
    n, folgen = 64, C.DELETE_FOLGEN[64]
    marken = block["marken"][:4]
    assert marken == [0, int(0.25 * n * n), n * n, 2 * n * n] and block["folgen"] == folgen
    from sbg_stats import mean, se
    for regel in D.REGELN:
        runs = [D.verlauf(regel, n, marken, C.SEED_DELETE + r) for r in range(folgen)]
        for i in range(4):
            assert block["regeln"][regel]["mean"][i] == pytest.approx(mean([r[i] for r in runs]), rel=1e-9)
            assert block["regeln"][regel]["se"][i] == pytest.approx(se([r[i] for r in runs]), rel=1e-9)
