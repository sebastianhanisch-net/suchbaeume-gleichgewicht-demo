"""Handbeispiele (von Hand nachrechenbar, mit erfundenen Schlüsseln 1 bis 7 bzw. 1 bis 5): die Zahlen der Einführung der App und der README stehen hier einzeln."""

import sbg_trees as T


def _build(struktur, folge, verfahren="Lehrbuch"):
    return T.build(struktur, folge, None, verfahren)


def test_naive_ascending_seven_keys_is_a_path_with_21_comparisons():
    b = _build("naiv", range(1, 8))
    assert (b.height, b.depth_sum, b.comps, b.rot) == (6, 21, 21, 0) and b.tree.depth_stats()[0] / 7 == 3.0


def test_avl_ascending_seven_keys_is_the_perfect_tree_with_four_rotations():
    b = _build("avl", range(1, 8))
    assert b.tree.shape() == (4, (2, (1, None, None), (3, None, None)), (6, (5, None, None), (7, None, None)))
    assert (b.height, b.depth_sum, b.rot) == (2, 10, 4)       # Rotationen beim Einfügen von 3, 5, 6 und 7


def test_red_black_textbook_ascending_seven_keys_by_hand():
    """Lehrbuch (Cormen et al.): 2s(1s, 4r(3s, 6s(5r, 7r))), 3 Rotationen (bei 3, 5, 7), 2 Fälle „Onkel rot“ (bei 4 und 6)."""
    b = _build("rb", range(1, 8))
    t = b.tree
    assert t.shape() == (2, (1, None, None), (4, (3, None, None), (6, (5, None, None), (7, None, None))))
    farben = {t.key[x]: t.col[x] for x in range(len(t.key))}
    assert farben == {1: T.BLACK, 2: T.BLACK, 3: T.BLACK, 4: T.RED, 5: T.RED, 6: T.BLACK, 7: T.RED}
    assert (b.height, b.depth_sum, b.rot, t.fall1) == (3, 12, 3, 2)


def test_red_black_okasaki_ascending_seven_keys_is_the_perfect_tree():
    b = _build("rb", range(1, 8), "Okasaki")
    assert (b.height, b.depth_sum) == (2, 10) and b.tree[0] == T.BLACK and T.tuple_rb_ok(b.tree)
    assert b.rb_verfahren == "Okasaki"


def test_splay_ascending_seven_keys_then_access_to_one():
    b = _build("splay", range(1, 8))
    t = b.tree
    assert (b.height, b.depth_sum, b.comps, b.rot) == (6, 21, 6, 6)       # je Einfügen ein Vergleich und eine Rotation
    r0 = t.rot
    assert t.access(1) == 7 and t.rot - r0 == 6                            # 7 Vergleiche, 6 Rotationen (Vergleiche − 1)
    assert t.shape() == (1, None, (6, (4, (2, None, (3, None, None)), (5, None, None)), (7, None, None)))
    assert t.depth_stats()[:2] == (15, 4)


def test_treap_hand_example_with_five_keys():
    """Schlüssel 1 bis 5 in dieser Reihenfolge mit den Prioritäten 3, 1, 4, 5, 2 (kleiner = näher an der Wurzel): Form 2(1, 5(3(-,4), -)), 3 Rotationen."""
    t = T.Treap()
    pri = {1: 3, 2: 1, 3: 4, 4: 5, 5: 2}
    for k in range(1, 6):
        t.insert(k, pri[k])
    assert t.shape() == (2, (1, None, None), (5, (3, None, (4, None, None)), None))
    assert t.rot == 3 and t.depth_stats()[:2] == (7, 3)


def test_ascending_tree_of_seven_in_the_two_red_black_methods_differ_in_height():
    assert _build("rb", range(1, 8)).height == 3 and _build("rb", range(1, 8), "Okasaki").height == 2
