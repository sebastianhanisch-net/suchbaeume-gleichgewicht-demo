"""Eingefrorene Tabellen (data/sbg_tables.json): Aufbau, Neu-Rechnen der schnellen Blöcke und der Anfänge der langen, Hilfsfunktionen.

Die langen Läufe (access etwa 40 s, delete etwa 4 min) prüft `tools/sbg_make_tables.py --check`; hier werden die Blöcke exact, order_table, order_big, disorder, der Rundlauf-Wert und die ersten Marken
des Löschens (test_oracle_delete.py) vollständig neu gerechnet und mit der Datei verglichen."""

import json

import pytest

import sbg_constants as C
import sbg_orders as O
import sbg_tables as TB
import sbg_trees as T
from sbg_rng import SplitMix64

DATA = TB.load()


def test_file_has_all_blocks_and_the_current_version():
    assert DATA["version"] == TB.VERSION
    assert set(TB.BLOCKS) <= set(DATA)


def test_structure_of_the_blocks_matches_the_constants():
    assert set(DATA["order_table"]) == set(O.REIHENFOLGEN)
    for o, cells in DATA["order_table"].items():
        assert set(cells) == set(C.STRUKTUREN_UI), o
        assert all(c["folgen"] == TB.folgen_fuer(o) for c in cells.values())
    assert set(DATA["order_big"]) == set(C.BIG_FOLGEN)
    assert "naiv" in DATA["order_big"]["zufällig"] and "naiv" not in DATA["order_big"]["aufsteigend"]
    assert set(DATA["disorder"]["swaps"]) == {str(s) for s in C.S_SWAP_OPTIONS}
    assert set(DATA["disorder"]["blocks"]) == {str(b) for b in C.BLOCK_OPTIONS}
    assert set(DATA["access"]["cells"]) == set(C.ACCESS_MUSTER)
    assert set(DATA["delete"]) == {str(n) for n in C.N_DELETE_OPTIONS}
    assert set(C.N_EXACT_OPTIONS) <= set(DATA["exact"]["n"])
    for n, b in DATA["delete"].items():
        assert b["folgen"] == C.DELETE_FOLGEN[int(n)] and b["faktoren"] == list(C.DELETE_MARKEN_FAKTOR[int(n)])
        assert set(b["regeln"]) == set(C.DELETE_REGELN) and len(b["marken"]) == len(b["regeln"]["treap"]["mean"])


def test_every_frozen_number_is_finite():
    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)
        elif isinstance(x, float):
            yield x

    zahlen = list(walk(DATA))
    assert len(zahlen) > 500 and all(abs(z) < 1e12 and z == z for z in zahlen)


@pytest.mark.parametrize("name", ["exact", "order_table", "order_big", "disorder"])
def test_fast_blocks_recompute_to_the_stored_values(name):
    neu = TB.BLOCKS[name]()
    tol = 2e-3 if name == "exact" else 1e-9                      # FFT: Rundung je nach Plattform; die Streuung (Wurzel aus einer Differenz) weicht Linux gegen Windows bis etwa 5e-4 relativ ab (2026-12-14)
    assert TB.differences(DATA[name], neu, rel=tol) == []


def test_round_trip_cell_recomputes_to_the_stored_values():
    assert TB.differences(DATA["access"]["cells"]["aufsteigende Rundläufe"], TB.rundlauf_cell()) == []


def test_save_and_load_round_trip(tmp_path):
    p = tmp_path / "t.json"
    TB.save({"a": {"x": [1.5, 2]}}, p)
    assert TB.load(p) == {"version": TB.VERSION, "a": {"x": [1.5, 2]}}
    assert json.loads(p.read_text(encoding="utf-8"))["version"] == TB.VERSION


def test_differences_reports_float_beyond_tolerance_missing_keys_and_lengths():
    assert TB.differences({"a": 1.0, "b": [1, 2]}, {"a": 1.0 + 1e-12, "b": [1, 2]}) == []
    assert len(TB.differences({"a": 1.0}, {"a": 1.1})) == 1
    assert len(TB.differences({"a": 1}, {"b": 1})) == 2
    assert len(TB.differences([1, 2], [1, 2, 3])) == 1
    assert len(TB.differences({"a": "x"}, {"a": "y"})) == 1
    assert len(TB.differences({"a": None}, {"a": 1.0})) == 1


def test_cells_by_hand_ascending_naive_tree_is_a_path():
    c = TB.order_cell("naiv", "aufsteigend", 11, 1)
    assert c["height"] == 10 and c["mean_depth"] == 5.0 and c["comps"] == 5.0 and c["rot"] == 0 and c["recolor"] is None
    a = TB.order_cell("avl", "aufsteigend", 7, 1)
    assert a["height"] == 2 and a["mean_depth"] == pytest.approx(10 / 7) and a["rot"] == pytest.approx(4 / 7)
    rb = TB.order_cell("rb", "aufsteigend", 7, 1)
    assert rb["height"] == 3 and rb["mean_depth"] == pytest.approx(12 / 7) and rb["rot"] == pytest.approx(3 / 7)
    ok = TB.order_cell("rb_okasaki", "aufsteigend", 7, 1)
    assert ok["height"] == 2 and ok["recolor"] is None and ok["rot"] == pytest.approx(4 / 7)
    sp = TB.order_cell("splay", "aufsteigend", 7, 1)
    assert sp["height"] == 6 and sp["comps"] == pytest.approx(6 / 7) and sp["rot"] == pytest.approx(6 / 7)


def test_cell_mean_over_sequences_and_standard_error():
    c = TB.order_cell("naiv", "zufällig", 50, 6)
    assert c["folgen"] == 6 and c["height_se"] > 0
    einzeln = [T.build("naiv", O.reihenfolge("zufällig", 50, SplitMix64(C.SEED_ORDER + r))).height for r in range(6)]
    assert c["height"] == pytest.approx(sum(einzeln) / 6)


def test_folgen_counts_follow_the_rules():
    assert TB.folgen_fuer("aufsteigend") == 1 and TB.folgen_fuer("Zickzack klein/groß", live=True) == 1
    assert TB.folgen_fuer("zufällig", live=True) == C.ORDER_FOLGEN_LIVE
    assert TB.folgen_fuer("zufällig") == 20 and TB.folgen_fuer("Blöcke, innen zufällig") == 8


def test_static_helpers_by_hand():
    assert TB.static_cost([0.5, 0.25, 0.25], [0, 1, 1]) == 0.5 * 1 + 0.25 * 2 + 0.25 * 2
    d = TB.full_tree_depths(7)
    assert d == [2, 1, 2, 0, 2, 1, 2] and sum(d) == 10
    assert sorted(TB.full_tree_depths(10)) == [0, 1, 1, 2, 2, 2, 2, 3, 3, 3]
    depths = TB.avl_static_depths(63, 0)
    assert len(depths) == 63 and min(depths) == 0 and max(depths) <= 7


def test_splay_run_counts_rotations_per_access_as_comparisons_minus_one():
    n = 63
    warm = list(range(n))
    messung = O.rundlaeufe(n, 4)[: 40 * 10]
    mean_c, se_c, rot, tree = TB.splay_run(n, warm, messung)
    assert rot == pytest.approx(mean_c - 1, rel=1e-9) and se_c >= 0 and tree.n == n


def test_naive_depths_edge_cases():
    assert TB.naive_depths([0]) == (0, 0)
    assert TB.naive_depths([0, 1, 2]) == (3, 2) and TB.naive_depths([1, 0, 2]) == (2, 1)
