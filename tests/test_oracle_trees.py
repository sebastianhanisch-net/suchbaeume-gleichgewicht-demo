"""Orakel der Bäume: ein anderer Rechenweg gegen `sbg_trees.py` (Definition, unabhängige Tupel-/Objekt-Fassungen aus tests/reference_trees.py, Aufzählung).

Geprüft wird Form, Rotationszahl, Umfärbungen und Invarianten aus der Form (nicht aus gespeicherten Höhen); dazu die Randfälle (n = 0, 1, 2, doppelte Schlüssel) und zwei absichtliche
Fehler (AVL ohne Doppelrotation, Rot-Schwarz ohne Fall), die die Prüfer finden müssen."""

import itertools
import math

import pytest

import reference_trees as REF
import sbg_exact as X
import sbg_orders as O
import sbg_tables as TB
import sbg_trees as T
from sbg_rng import SplitMix64


def _perm(n, seed):
    return O.permutation(n, SplitMix64(seed))


def _fill(tree, folge):
    comps = 0
    for k in folge:
        comps += tree.insert(k)
    return comps


# ---------------------------------------------------------------- naiver Baum
def test_naive_tree_equals_the_functional_tuple_tree_and_comparisons_are_the_depth_sum():
    for seed in range(60):
        n = 1 + seed % 40
        folge = _perm(n, seed)
        t = T.NaiveTree()
        comps = _fill(t, folge)
        ref = REF.bst_build(folge)
        assert t.shape() == ref
        assert comps == REF.tiefensumme(ref) == t.depth_stats()[0]
        assert t.depth_stats()[1] == REF.hoehe(ref)
        assert t.links_ok() and t.order_ok()


def test_naive_depths_by_cartesian_tree_equals_the_real_insertion():
    for seed in range(80):
        n = 1 + (seed * 7) % 90
        folge = _perm(n, 100 + seed) if seed % 3 else O.vertauschungen(n, 3, SplitMix64(seed))
        total, height = TB.naive_depths(folge)
        ref = REF.bst_build(folge)
        assert total == REF.tiefensumme(ref) and height == REF.hoehe(ref)


def test_every_insertion_order_of_up_to_six_keys_gives_a_catalan_number_of_shapes():
    for n in range(1, 7):
        formen = {REF.bst_build(p) for p in itertools.permutations(range(n))}
        assert len(formen) == math.comb(2 * n, n) // (n + 1)


# ---------------------------------------------------------------- Treap
def test_treap_shape_is_the_cartesian_tree_of_the_priorities_and_rotation_counts_agree():
    for seed in range(120):
        n = 1 + seed % 40
        schluessel = _perm(n, seed)
        prios = _perm(n, 1000 + seed)
        t = T.Treap()
        for k in schluessel:
            t.insert(k, prios[k])
        ref_cnt = [0]
        ref = None
        for k in schluessel:
            ref = REF.tr_ins_rot(ref, k, prios[k], ref_cnt)
        assert t.shape() == REF.tr_ohne_prio(ref)
        assert t.rot == ref_cnt[0]
        assert t.shape() == REF.bst_build(sorted(range(n), key=lambda k: prios[k]))   # Form = naives Einfügen in Prioritätsreihenfolge
        assert t.heap_ok() and t.links_ok()


def test_treap_shape_does_not_depend_on_the_insertion_order():
    n = 25
    prios = _perm(n, 5)
    formen = set()
    for seed in range(10):
        t = T.Treap()
        for k in _perm(n, 50 + seed):
            t.insert(k, prios[k])
        formen.add(str(t.shape()))
    assert len(formen) == 1


def test_treap_without_given_priorities_draws_them_from_the_generator():
    t = T.Treap(SplitMix64(9))
    _fill(t, range(30))
    assert t.heap_ok() and t.order_ok() and t.depth_stats()[1] < 29


# ---------------------------------------------------------------- AVL
def test_avl_shape_and_rotations_equal_the_functional_tuple_version():
    for seed in range(150):
        n = 1 + seed % 70
        folge = _perm(n, seed) if seed % 2 else (list(range(n)) if seed % 4 == 0 else O.zickzack(n))
        t = T.AVLTree()
        _fill(t, folge)
        ref, cnt = None, [0]
        for k in folge:
            ref = REF.avl_ins(ref, k, cnt)
        assert t.shape() == REF.avl_form(ref)
        assert t.rot == cnt[0]
        assert t.balance_ok() and T.avl_ok_from_form(t) and REF.avl_ok(ref)


def test_avl_rotations_for_ascending_keys_are_n_minus_bit_length():
    for n in list(range(1, 130)) + [255, 256, 300, 511, 512]:
        t = T.AVLTree()
        _fill(t, range(n))
        assert t.rot == n - n.bit_length(), n


def test_avl_height_never_exceeds_the_largest_avl_height_from_the_definition():
    maxh = REF.avl_max_hoehen_aus_definition(120)
    for n in range(1, 121):
        assert X.avl_max_height(n) == maxh[n], n          # Formel (Fibonacci-artig) gegen die Definition
    for seed in range(60):
        n = 1 + seed * 2
        t = T.AVLTree()
        _fill(t, _perm(n, seed))
        assert t.depth_stats()[1] <= maxh[n]


# ---------------------------------------------------------------- Rot-Schwarz (Lehrbuch)
def _rb_as_reference_tuple(t: T.RBTree, x=None):
    """Farbe in der Schreibweise der Vergleichsfassung (rot = 0, schwarz = 1): (Farbe, links, Schlüssel, rechts)."""
    if x is None:
        x = t.root
    if x == -1:
        return None
    c = REF.R_ if t.col[x] == T.RED else REF.B_
    return (c, _rb_as_reference_tuple(t, t.L[x]) if t.L[x] != -1 else None, t.key[x], _rb_as_reference_tuple(t, t.R[x]) if t.R[x] != -1 else None)


def test_red_black_textbook_equals_the_clrs_node_objects_including_colours_rotations_and_recolours():
    for seed in range(150):
        n = 1 + seed % 80
        folge = _perm(n, seed) if seed % 3 else list(range(n))
        t = T.RBTree()
        _fill(t, folge)
        cl = REF.CLRS()
        for k in folge:
            cl.insert(k)
        assert _rb_as_reference_tuple(t) == cl.als_tupel()
        assert t.rot == cl.rot and t.fall1 == cl.fall1
        assert t.recolor == cl.umfaerbungen()
        assert t.rb_ok() and REF.rb_ok(cl.als_tupel())
        assert t.depth_stats()[1] <= 2 * math.log2(n + 1) - 1 + 1e-9      # Schranke in Kanten (Literatur, hier an Instanzen geprüft)


def test_red_black_textbook_and_okasaki_give_different_shapes_for_the_same_sequence():
    t = T.RBTree()
    _fill(t, range(1, 8))
    ok, _c, _r = T.okasaki_build(range(1, 8))
    assert t.depth_stats()[1] == 3 and T.tuple_depth_stats(ok)[1] == 2
    assert t.shape() != tuple_to_shape(ok)


def tuple_to_shape(t):
    return None if t is None else (t[2], tuple_to_shape(t[1]), tuple_to_shape(t[3]))


def _colours_as_reference(t):
    """Tupelbaum mit den Farben der Vergleichsfassung (rot = 0, schwarz = 1)."""
    if t is None:
        return None
    return (REF.R_ if t[0] == T.RED else REF.B_, _colours_as_reference(t[1]), t[2], _colours_as_reference(t[3]))


def test_okasaki_equals_the_independent_functional_copy_and_obeys_the_rules():
    for seed in range(150):
        n = 1 + seed % 90
        folge = _perm(n, seed) if seed % 2 else list(range(n))
        ref = None
        for k in folge:
            ref = REF.rb_ins(ref, k)
        mine, comps, rots = T.okasaki_build(folge)
        assert _colours_as_reference(mine) == ref
        assert T.tuple_rb_ok(mine) and REF.rb_ok(ref)
        assert T.tuple_inorder(mine) == sorted(folge)
        assert rots >= 0 and comps >= 0


def _pfad_knoten(t, x):
    """Zahl der Knoten auf dem Suchweg von x im Tupelbaum (Farbe, links, Schlüssel, rechts) vor dem Einfügen."""
    n = 0
    while t is not None:
        n += 1
        t = t[1] if x < t[2] else t[3]
    return n


def test_okasaki_comparisons_are_the_nodes_on_the_search_path_of_the_current_tree():
    for seed in range(40):
        n = 1 + seed % 60
        t = None
        for k in _perm(n, seed):
            erwartet = _pfad_knoten(t, k)
            t, c, _r = T.okasaki_insert(t, k)
            assert c == erwartet


# ---------------------------------------------------------------- Splay
def test_splay_equals_the_functional_version_in_shape_comparisons_and_rotations():
    for seed in range(100):
        n = 2 + seed % 50
        t = T.SplayTree()
        ref = None
        comps = rots = rc = rr = 0
        for k in _perm(n, seed):
            comps += t.insert(k)
            ref, r, c = REF.splay_einfuegen(ref, k)
            rr += r
            rc += c
        assert t.shape() == ref and t.rot == rr and comps == rc
        for k in _perm(n, 300 + seed)[: n // 2 + 1]:
            r0 = t.rot
            c = t.access(k)
            ref, r, c2 = REF.splay_pfad(ref, k)
            assert t.shape() == ref and c == c2 and t.rot - r0 == r == c - 1   # Rotationen eines Zugriffs = Vergleiche − 1
            assert t.key[t.root] == k and t.links_ok() and t.order_ok()


def test_splay_access_lemma_holds_on_instances():
    """Zugriffslemma (Sleator und Tarjan 1985): Rotationen + Potentialänderung <= 3 (log2 n − log2 s_x) + 1, s_x = Größe des Teilbaums von x vor dem Zugriff."""
    for seed in range(25):
        n = 2 + seed * 3
        ref = None
        for k in _perm(n, seed):
            ref = REF.bst_ins(ref, k)
        rng = SplitMix64(seed)
        for _ in range(25):
            k = rng.below(n)
            sx = dict(REF.knoten_gewichte(ref))[k]
            phi0 = REF.potential(ref)
            ref, rot, _c = REF.splay_pfad(ref, k)
            assert rot + REF.potential(ref) - phi0 <= 3 * (math.log2(n) - math.log2(sx)) + 1 + 1e-9


# ---------------------------------------------------------------- Randfälle
@pytest.mark.parametrize("cls", [T.NaiveTree, T.Treap, T.AVLTree, T.RBTree, T.SplayTree])
def test_edge_cases_empty_one_two_keys_and_duplicates(cls):
    t = cls(SplitMix64(1)) if cls is T.Treap else cls()
    assert t.depth_stats() == (0, -1, 0) and t.inorder() == [] and t.shape() is None and t.links_ok()
    assert t.find(3) == (-1, 0)
    assert t.insert(5) == 0 and t.depth_stats() == (0, 0, 1) and t.shape() == (5, None, None)
    with pytest.raises(ValueError):
        t.insert(5)                                       # doppelter Schlüssel wird abgelehnt, nicht gezählt
    t.insert(9)
    assert t.n == 2 and t.inorder() == [5, 9] and t.links_ok() and t.order_ok()


def test_okasaki_rejects_duplicates_and_handles_the_empty_tree():
    assert T.tuple_depth_stats(None) == (0, -1, 0) and T.tuple_rb_ok(None)
    t, c, r = T.okasaki_insert(None, 4)
    assert t == (T.BLACK, None, 4, None) and c == 0 and r == 0
    with pytest.raises(ValueError):
        T.okasaki_insert(t, 4)


def test_splay_access_to_the_root_and_to_a_missing_key():
    t = T.SplayTree()
    _fill(t, [2, 1, 3])
    r0 = t.rot
    assert t.access(t.key[t.root]) == 1 and t.rot == r0       # Zugriff auf die Wurzel: ein Vergleich, keine Rotation
    with pytest.raises(KeyError):
        t.access(99)


def test_last_node_can_be_deleted_in_naive_tree_and_treap():
    t = T.NaiveTree()
    t.insert(1)
    t.delete(1, "nachfolger")
    assert t.n == 0 and t.root == -1 and t.depth_stats() == (0, -1, 0)
    tp = T.Treap(SplitMix64(2))
    tp.insert(1)
    tp.delete(1)
    assert tp.n == 0 and tp.root == -1
    with pytest.raises(KeyError):
        tp.delete(1)


# ---------------------------------------------------------------- absichtliche Fehler werden gefunden
def test_avl_without_double_rotation_is_caught_by_the_checkers():
    class AvlOhneDoppelrotation(T.AVLTree):
        """Wie AVLTree, aber im Doppelfall (Knick) nur eine Einzelrotation."""

        def insert(self, k):
            z, c = self.attach(k)
            L, R, P, h = self.L, self.R, self.P, self.h
            y = P[z]
            while y != -1:
                self._update(y)
                bal = self._height(L[y]) - self._height(R[y])
                if bal > 1:
                    self.rotate_up(L[y])
                    break
                if bal < -1:
                    self.rotate_up(R[y])
                    break
                y = P[y]
            return c

    t = AvlOhneDoppelrotation()
    _fill(t, [1, 3, 2])
    assert not T.avl_ok_from_form(t) and t.shape() != REF.avl_form(REF.avl_ins(REF.avl_ins(REF.avl_ins(None, 1, [0]), 3, [0]), 2, [0]))
    gefunden = 0
    for seed in range(40):
        n = 3 + seed % 25
        folge = _perm(n, seed)
        t = AvlOhneDoppelrotation()
        _fill(t, folge)
        if not T.avl_ok_from_form(t) or t.inorder() != sorted(folge):
            gefunden += 1
    assert gefunden >= 1


def test_red_black_without_the_recolour_case_is_caught_by_the_checkers():
    class RbOhneUmfaerben(T.RBTree):
        """Wie RBTree, aber der Onkel zählt nie als rot: der Fall „Onkel rot“ fehlt."""

        def insert(self, k):
            z, c = self.attach(k)
            L, R, P, col = self.L, self.R, self.P, self.col
            while P[z] != -1 and col[P[z]] == T.RED:
                p = P[z]
                g = P[p]
                if (L[g] == p) != (L[p] == z):
                    self.rotate_up(z)
                    p = z
                col[p] = T.BLACK
                col[g] = T.RED
                self.rotate_up(p)
                break
            if col[self.root] == T.RED:
                col[self.root] = T.BLACK
            return c

    gefunden = 0
    for seed in range(40):
        n = 4 + seed % 25
        t = RbOhneUmfaerben()
        _fill(t, _perm(n, seed))
        if not T.rb_ok_from_form(t):
            gefunden += 1
    assert gefunden >= 1


def test_reference_okasaki_without_the_right_right_case_is_wrong_on_1_2_3():
    t = None
    for k in range(1, 4):
        t = REF.rb_ins_fehler(t, k)
    assert REF.rb_hoehe(t) == 2
    t = None
    for k in range(1, 4):
        t = T.okasaki_insert(t, k)[0]
    assert T.tuple_depth_stats(t)[1] == 1                      # richtig: Höhe 1


# ---------------------------------------------------------------- Aufbau über `build`
def test_build_reports_the_same_numbers_as_the_trees_and_rejects_unknown_structures():
    folge = _perm(40, 3)
    for s in ("naiv", "avl", "rb", "splay"):
        b = T.build(s, folge)
        assert b.n == 40 and b.depth_sum == b.tree.depth_stats()[0] and b.height == b.tree.depth_stats()[1]
    b = T.build("treap", folge, SplitMix64(1))
    assert b.tree.heap_ok() and b.rb_verfahren is None
    assert T.build("rb", folge, None, "Okasaki").rb_verfahren == "Okasaki" and T.build("rb", folge).rb_verfahren == "Lehrbuch"
    with pytest.raises(ValueError):
        T.build("btree", folge)


def test_nodes_for_drawing_lists_every_node_with_its_depth_and_colour_only_for_red_black():
    for s, verfahren in (("avl", "Lehrbuch"), ("rb", "Lehrbuch"), ("rb", "Okasaki")):
        b = T.build(s, [3, 1, 4, 5, 2, 6, 7], None, verfahren)
        nodes = T.nodes_for_drawing(b)
        assert sorted(n[0] for n in nodes) == [1, 2, 3, 4, 5, 6, 7]
        assert sum(n[1] for n in nodes) == b.depth_sum
        assert all((n[3] is None) == (s != "rb") for n in nodes)
    assert T.nodes_for_drawing(T.build("naiv", [])) == []
