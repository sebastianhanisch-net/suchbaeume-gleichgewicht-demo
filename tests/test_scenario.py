"""Zufall: Kopie des SplitMix64 (Hash gegen die gespeicherte Vorlagenfassung), Reihenfolgen und Zugriffsfolgen mit Handwerten, getrennte Zufalls-Seeds je Zweck."""

import hashlib
from collections import Counter
from pathlib import Path

import pytest

import sbg_constants as C
import sbg_orders as O
from sbg_rng import SplitMix64

ROOT = Path(__file__).resolve().parent.parent
RNG_SHA256 = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"
TEMPLATE = ROOT.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py"


def _normalised(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def test_rng_copy_is_the_stored_template_version():
    assert hashlib.sha256(_normalised(ROOT / "sbg_rng.py")).hexdigest() == RNG_SHA256


def test_rng_copy_equals_the_template_if_it_is_there():
    if not TEMPLATE.exists():
        pytest.skip("Vorlage liegt in dieser Umgebung nicht vor")
    assert _normalised(ROOT / "sbg_rng.py") == _normalised(TEMPLATE)


def test_rng_hand_values_are_the_published_splitmix64_values():
    """Erste Ausgaben von SplitMix64 mit Zufalls-Seed 0 (Referenzwerte der Autoren des Verfahrens)."""
    r = SplitMix64(0)
    assert [r.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_rng_is_deterministic_and_in_range():
    a, b = SplitMix64(35), SplitMix64(35)
    xs = [a.random() for _ in range(5)]
    assert xs == [b.random() for _ in range(5)] and all(0.0 <= x < 1.0 for x in xs)
    assert SplitMix64(1).next_u64() != SplitMix64(2).next_u64()


def test_the_seeds_of_the_purposes_are_separate_ranges():
    seeds = [C.SEED_ORDER, C.SEED_DISORDER, C.SEED_PRIO, C.SEED_ASSIGN, C.SEED_ACCESS, C.SEED_DELETE]
    assert len(set(seeds)) == 6
    assert min(abs(a - b) for a in seeds for b in seeds if a != b) >= 100_000


# ---------------------------------------------------------------- Reihenfolgen
@pytest.mark.parametrize("name", O.REIHENFOLGEN)
@pytest.mark.parametrize("n", [1, 2, 7, 31, 100])
def test_every_order_is_a_permutation_of_the_keys(name, n):
    assert sorted(O.reihenfolge(name, n, SplitMix64(3))) == list(range(n))


def test_orders_hand_values():
    assert O.zickzack(7) == [0, 6, 1, 5, 2, 4, 3] and O.zickzack(1) == [0] and O.zickzack(2) == [0, 1]
    assert O.reihenfolge("aufsteigend", 5, None) == [0, 1, 2, 3, 4]
    assert O.vertauschungen(10, 0, SplitMix64(1)) == list(range(10))
    assert O.block_size(100) == 12 and O.block_size(7) == 2 and O.block_size(512) == 64 and O.block_size(1000) == 64


def test_swaps_change_at_most_two_positions_each_and_blocks_stay_in_their_ranges():
    a = O.vertauschungen(200, 5, SplitMix64(4))
    assert sum(1 for i, x in enumerate(a) if x != i) <= 10
    b = O.bloecke(100, 10, SplitMix64(4))
    for start in range(0, 100, 10):
        assert sorted(b[start:start + 10]) == list(range(start, start + 10))
    assert b != list(range(100))


def test_deterministic_orders_need_one_sequence_and_random_ones_do_not():
    assert set(O.DETERMINISTISCH) == {"aufsteigend", "Zickzack klein/groß"}
    for name in O.DETERMINISTISCH:
        assert O.reihenfolge(name, 20, SplitMix64(1)) == O.reihenfolge(name, 20, SplitMix64(2))
    assert O.reihenfolge("zufällig", 20, SplitMix64(1)) != O.reihenfolge("zufällig", 20, SplitMix64(2))


def test_a_random_permutation_is_uniform_for_three_keys():
    counts = Counter(tuple(O.permutation(3, SplitMix64(s))) for s in range(6000))
    assert len(counts) == 6 and all(900 < c < 1100 for c in counts.values())


def test_unknown_order_name_is_rejected():
    with pytest.raises(ValueError):
        O.reihenfolge("rückwärts", 5, SplitMix64(1))


# ---------------------------------------------------------------- Zugriffsfolgen
def test_zipf_weights_hand_values():
    """s = 1, n = 3: Gewichte 1, 1/2, 1/3, Summe 11/6: p = 6/11, 3/11, 2/11."""
    assert O.zipf_weights(3, 2) == pytest.approx([6 / 11, 3 / 11, 2 / 11], abs=1e-15)
    q = O.zipf_weights(4, 4)                       # s = 2: 1, 1/4, 1/9, 1/16
    assert q[1] / q[0] == pytest.approx(0.25, abs=1e-15) and q[3] / q[0] == pytest.approx(1 / 16, abs=1e-15)
    h = O.zipf_weights(3, 1)                       # s = 0,5: 1, 1/sqrt(2), 1/sqrt(3)
    assert h[1] / h[0] == pytest.approx(2 ** -0.5, abs=1e-15) and h[2] / h[0] == pytest.approx(3 ** -0.5, abs=1e-15)
    assert O.zipf_weights(5, 0) == pytest.approx([0.2] * 5)
    t = O.zipf_weights(3, 3)                       # s = 1,5: 1, 2^-1,5, 3^-1,5
    assert t[1] / t[0] == pytest.approx(2 ** -1.5, abs=1e-15) and t[2] / t[0] == pytest.approx(3 ** -1.5, abs=1e-15)


@pytest.mark.parametrize("s2", range(5))
def test_zipf_weights_are_normalised_and_decreasing(s2):
    w = O.zipf_weights(1023, s2)
    assert abs(sum(w) - 1.0) < 1e-12 and all(a >= b for a, b in zip(w, w[1:]))


def test_zipf_exponent_outside_the_offered_values_is_rejected():
    for bad in (-1, 5):
        with pytest.raises(ValueError):
            O.zipf_weights(10, bad)


def test_drawing_by_weights_follows_the_weights_and_maps_ranks_to_keys():
    rank_to_key = [2, 0, 1]
    folge = O.draw_by_weights(SplitMix64(9), [0.5, 0.3, 0.2], rank_to_key, 20000)
    c = Counter(folge)
    assert c[2] / 20000 == pytest.approx(0.5, abs=0.02) and c[0] / 20000 == pytest.approx(0.3, abs=0.02) and c[1] / 20000 == pytest.approx(0.2, abs=0.02)


def test_round_trips_and_temporal_locality():
    assert O.rundlaeufe(3, 2) == [0, 1, 2, 0, 1, 2]
    f0 = O.zeitliche_naehe(100, 0.0, 8, 4000, SplitMix64(1))
    assert max(f0) < 100 and len(set(f0)) > 90                       # q = 0: gleichverteilt
    f1 = O.zeitliche_naehe(1000, 0.99, 8, 4000, SplitMix64(1))
    assert len(set(f1)) < 200                                        # q = 0,99, Fenster 8: wenige verschiedene Schlüssel
    assert all(0 <= k < 1000 for k in f1)
    f2 = O.zeitliche_naehe(1000, 1.0, 4, 100, SplitMix64(1))
    assert len(set(f2)) == 1                                         # q = 1: nach dem ersten Zufall nur noch Wiederholungen aus dem Fenster
