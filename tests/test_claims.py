"""Jede Zahl der README (Abschnitte „Befunde“ und „Befunde und Korrekturen“) wird aus den eingefrorenen Tabellen und den exakten Formeln neu gebildet und muss im Wortlaut der README stehen.

Die Tabellen selbst werden von tests/test_tables.py und `tools/sbg_make_tables.py --check` neu gerechnet; hier hängt der Text an den Zahlen (nicht umgekehrt)."""

import re
from pathlib import Path

import pytest

import sbg_constants as C
import sbg_evaluation as ev
import sbg_exact as X
import sbg_tables as TB
from sbg_stats import de

ROOT = Path(__file__).resolve().parent.parent
README = re.sub("[  ]", " ", (ROOT / "README.md").read_text(encoding="utf-8"))
T = TB.load()
O2 = T["order_table"]
O20 = T["order_big"]
DIS = T["disorder"]
ACC = T["access"]["cells"]
DEL = T["delete"]


def has(fragment):
    assert fragment in README, fragment


def pct(x, digits=1):
    """Prozent mit Vorzeichen, Minus als echtes Minuszeichen (so steht es in der README)."""
    s = de(abs(x), digits)
    return ("+" if x >= 0 else "−") + s + " %"


def _c(tab, o, s):
    return tab[o][s]


# ---------------------------------------------------------------- Experiment 1
def test_ascending_n2000_naive_path_and_heights():
    n = C.N_TABLE
    a = O2["aufsteigend"]
    assert a["naiv"]["height"] == n - 1 and a["naiv"]["mean_depth"] == 999.5 and a["naiv"]["comps"] == 999.5
    has(f"Höhe {n - 1} (Pfad), mittlere Tiefe {de(a['naiv']['mean_depth'], 1)}, {de(a['naiv']['comps'], 1)} Vergleiche je Einfügen")
    opt = X.optimal_height(n)
    has(f"optimal {opt}")
    has(f"AVL {int(a['avl']['height'])}, Okasaki {int(a['rb_okasaki']['height'])}, Rot-Schwarz Lehrbuch {int(a['rb']['height'])}, Treap {int(a['treap']['height'])}, Splay {int(a['splay']['height'])}")
    assert int(a["avl"]["height"]) == opt
    has("(18, 15 oder 10 bei n = 2000)")
    assert (int(a["rb"]["height"]), int(a["rb_okasaki"]["height"]), int(a["avl"]["height"])) == (18, 15, 10)


def test_ascending_n20000_heights():
    n = C.N_TABLE_BIG
    a = O20["aufsteigend"]
    opt = X.optimal_height(n)
    has(f"(optimal {opt})")
    has(f"AVL {int(a['avl']['height'])}, Okasaki {int(a['rb_okasaki']['height'])}, Rot-Schwarz Lehrbuch {int(a['rb']['height'])}")
    assert (int(a["avl"]["height"]), int(a["rb_okasaki"]["height"]), int(a["rb"]["height"]), opt) == (14, 18, 25, 14)


def test_avl_rotation_count_for_ascending_keys_is_n_minus_bit_length():
    n = C.N_TABLE
    a = O2["aufsteigend"]["avl"]
    assert a["rot"] * n == pytest.approx(n - n.bit_length()) and n - n.bit_length() == 1989
    has(f"{de(a['rot'], 3)} (genau n − Stellenzahl(n) = {n - n.bit_length()} Rotationen)")


def test_red_black_textbook_ascending_costs():
    a = O2["aufsteigend"]
    has(f"{de(a['rb']['rot'], 3)} Rotationen und {de(a['rb']['recolor'], 3)} Umfärbungen je Einfügen, {de(a['rb']['comps'], 2)} Vergleiche je Einfügen (AVL: {de(a['avl']['comps'], 2)})")


def test_splay_ascending_is_cheap_to_build_and_a_path():
    s = O2["aufsteigend"]["splay"]
    has(f"{de(s['comps'], 3)} Vergleich und {de(s['rot'], 3)} Rotation je Einfügen, Höhe {int(s['height'])}")


def test_random_order_n2000_heights_and_mean_depths():
    z = O2["zufällig"]
    assert z["naiv"]["folgen"] == 20
    has("Mittel über 20 Folgen (Höhe)")
    has(f"naiv {de(z['naiv']['height'], 1)}, Treap {de(z['treap']['height'], 1)}, Splay {de(z['splay']['height'], 1)}, AVL {de(z['avl']['height'], 1)}, "
        f"Rot-Schwarz Lehrbuch {de(z['rb']['height'], 1)}, Okasaki {de(z['rb_okasaki']['height'], 1)} (optimal {X.optimal_height(C.N_TABLE)})")
    n = C.N_TABLE
    has(f"naiv {de(z['naiv']['mean_depth'], 2)}; exakter Zufallsbaum {de(X.random_mean_depth(n), 2)}; AVL {de(z['avl']['mean_depth'], 2)}; optimal {de(X.optimal_mean_depth(n), 2)}")
    has(f"bei der Höhe liegt er doppelt so hoch: 24 gegen 12 (AVL), alles bei n = {n}")
    assert round(z["naiv"]["height"]) == 24 and round(z["avl"]["height"]) == 12
    has(f"nicht schlechter als der Zufallsbaum ({de(z['naiv']['mean_depth'], 2)} gegen {de(X.random_mean_depth(n), 2)}), liegt aber rund ein Drittel über AVL und Rot-Schwarz "
        f"({de(z['avl']['mean_depth'], 2)} und {de(z['rb']['mean_depth'], 2)})")
    assert 1.3 < z["naiv"]["mean_depth"] / z["avl"]["mean_depth"] < 1.37 and 1.3 < z["naiv"]["mean_depth"] / z["rb"]["mean_depth"] < 1.37
    has(f"bei der mittleren Tiefe liegen beide nahe beieinander ({de(z['rb']['mean_depth'], 2)} und {de(z['avl']['mean_depth'], 2)})")
    has(f"leicht ({de(z['rb']['height'], 1)} gegen {de(z['avl']['height'], 1)} bei n = {n})")


def test_random_order_n20000_heights():
    z = O20["zufällig"]
    assert z["naiv"]["folgen"] == 4
    has("Mittel über 4 Folgen (Höhe; optimal 14)")
    has(f"naiv {de(z['naiv']['height'], 1)}, AVL {de(z['avl']['height'], 1)}, Rot-Schwarz Lehrbuch {de(z['rb']['height'], 1)}, Okasaki {de(z['rb_okasaki']['height'], 1)}")
    assert X.optimal_height(C.N_TABLE_BIG) == 14


def test_treap_stays_a_random_tree_for_every_disorder_cell():
    zellen = list(DIS["swaps"].values()) + list(DIS["blocks"].values())
    assert len(zellen) == 14
    lo, hi = min(c["treap_mean_depth"] for c in zellen), max(c["treap_mean_depth"] for c in zellen)
    has(f"mittlere Tiefe {de(lo, 1)} bis {de(hi, 1)} in allen {len(zellen)} Zellen")


# ---------------------------------------------------------------- Experiment 2
def test_disorder_swaps_and_blocks_numbers():
    sw, bl = DIS["swaps"], DIS["blocks"]
    assert sw["5"]["folgen"] == 100 and bl["2"]["folgen"] == 100
    has("(100 Folgen; mittlere Tiefe, Wurzel 0)")
    has(f"s = 5: {de(sw['5']['naiv_mean_depth'], 1)} ± {de(sw['5']['naiv_mean_depth_se'], 1)} (Einzelfolgen {de(sw['5']['naiv_mean_depth_min'], 1)} bis {de(sw['5']['naiv_mean_depth_max'], 1)})")
    has(f"s = 20: {de(sw['20']['naiv_mean_depth'], 1)}; s = 100: {de(sw['100']['naiv_mean_depth'], 1)}; s = 400: {de(sw['400']['naiv_mean_depth'], 1)}; "
        f"s = 2000 (= n): {de(sw['2000']['naiv_mean_depth'], 2)}; s = 8000: {de(sw['8000']['naiv_mean_depth'], 2)}")
    has(f"Blockgröße 2: {de(bl['2']['naiv_mean_depth'], 1)}; 32: {de(bl['32']['naiv_mean_depth'], 1)}; 512: {de(bl['512']['naiv_mean_depth'], 1)}; 2000: {de(bl['2000']['naiv_mean_depth'], 2)}")
    has(f"{de(sw['5']['naiv_mean_depth'], 1)} ± {de(sw['5']['naiv_mean_depth_se'], 1)} bei Einzelfolgen von {de(sw['5']['naiv_mean_depth_min'], 1)} bis {de(sw['5']['naiv_mean_depth_max'], 1)}")


def test_distance_to_the_exact_random_tree():
    ref = DIS["random_mean_depth"]
    assert ref == X.random_mean_depth(C.N_DISORDER)
    d_n = DIS["swaps"]["2000"]["naiv_mean_depth"] / ref - 1
    d_4n = DIS["swaps"]["8000"]["naiv_mean_depth"] / ref - 1
    has(f"exakten Zufallsbaum ({de(ref, 2)}), Basis: Zufallsbaum")
    has(f"s = 2000: {pct(d_n * 100)}; s = 8000 (= 4 n): {pct(d_4n * 100)}")
    has(f"Der Abstand zum Zufallsbaum ist bei s = n {pct(d_n * 100)} und bei s = 4 n {pct(d_4n * 100)}")
    d_400 = DIS["swaps"]["400"]["naiv_mean_depth"] / ref - 1
    has(f"bei s = 400 liegt der naive Baum noch {pct(d_400 * 100, 0)} über dem Zufallsbaum, bei s = n (2000) {pct(d_n * 100, 0)}; dazwischen ist nichts gemessen")


# ---------------------------------------------------------------- Experiment 3
def test_exact_height_table():
    ex = T["exact"]
    idx = {n: ex["n"].index(n) for n in (100, 1000, 10000, 100000)}
    e = [de(ex["e_height"][idx[n]], 2) for n in idx]
    sd = [de(ex["sd_height"][idx[n]], 2) for n in idx]
    has(f"{e[0]} / {e[1]} / {e[2]} / {e[3]} (Streuung {sd[0]} / {sd[1]} / {sd[2]} / {sd[3]})")
    opt = " / ".join(str(X.optimal_height(n)) for n in idx)
    avl = " / ".join(str(X.avl_max_height(n)) for n in idx)
    has(f"{opt}; {avl}")
    assert (opt, avl) == ("6 / 9 / 13 / 16", "8 / 13 / 17 / 22")


def test_mean_depth_ratios_in_both_zero_points():
    r = {n: X.random_mean_depth(n) / X.optimal_mean_depth(n) for n in (100, 1000, 10000, 100000, 131072)}
    has(f"{de(r[100], 2)} / {de(r[1000], 2)} / {de(r[10000], 2)} / {de(r[100000], 2)} (n = 131072: {de(r[131072], 2)})")
    c100 = (X.random_mean_depth(100) + 1) / (X.optimal_mean_depth(100) + 1)
    c131 = (X.random_mean_depth(131072) + 1) / (X.optimal_mean_depth(131072) + 1)
    has(f"{de(c100, 2)} (n = 100) bis {de(c131, 2)} (n = 131072)")
    has("das 1,35- bis 1,38-Fache der optimalen")
    has("das 1,29- bis 1,36-Fache")
    assert min(r.values()) > 1.345 and max(r.values()) < 1.385 and 1.285 < c100 and c131 < 1.365
    has("2 ln 2 = 1,386")


def test_height_share_of_the_literature_constant():
    ex = T["exact"]
    row1 = ev.exact_row(T, 1000)
    row2 = ev.exact_row(T, 100000)
    has(f"{de(row1['share_of_alpha'], 2)} und {de(row2['share_of_alpha'], 2)} (4,311 aus der Literatur, Lesestufe S)")
    assert ex["n"].index(1000) >= 0


# ---------------------------------------------------------------- Experiment 4
def test_access_zipf_numbers():
    s1, s0, s2 = ACC["Zipf s = 1"], ACC["gleichverteilt (Zipf s = 0)"], ACC["Zipf s = 2"]
    has(f"Optimum {de(s1['optimum'], 2)} (Band über 20 Zuordnungen {de(s1['optimum_assign_min'], 2)} bis {de(s1['optimum_assign_max'], 2)}), AVL {de(s1['avl'], 2)}, "
        f"Splay {de(s1['splay'], 2)} und dazu {de(s1['splay_rot'], 2)} Rotationen (zusammen {de(s1['splay'] + s1['splay_rot'], 2)})")
    has(f"Optimum {de(s0['optimum'], 2)}, AVL {de(s0['avl'], 2)}, Splay {de(s0['splay'], 2)} und {de(s0['splay_rot'], 2)} Rotationen")
    has(f"Optimum {de(s2['optimum'], 2)}, AVL {de(s2['avl'], 2)}, Splay {de(s2['splay'], 2)} und {de(s2['splay_rot'], 2)} Rotationen (zusammen {de(s2['splay'] + s2['splay_rot'], 2)})")
    has(f"Zipf s = 1: Splay {de(s1['splay'], 2)} Vergleiche **und** {de(s1['splay_rot'], 2)} Rotationen gegen AVL {de(s1['avl'], 2)}")
    has(f"Band {de(s1['optimum_assign_min'], 2)} bis {de(s1['optimum_assign_max'], 2)} über 20 Zuordnungen); die Tabelle zeigt Band und die verwendete Zuordnung ({de(s1['optimum'], 2)})")
    assert s1["assignments"] == 20
    has(f"Der Zufallsbaum bei n = 1023 hat exakt {de(s1['random_tree'], 2)} Vergleiche je Zugriff")
    assert s1["random_tree"] == pytest.approx(X.random_mean_depth(1023) + 1)


def test_access_roundtrips_and_temporal_locality_numbers():
    rl = ACC["aufsteigende Rundläufe"]
    has(f"erste Runde Splay {de(rl['splay_first'], 2)} Vergleiche, danach {de(rl['splay'], 2)} und {de(rl['splay_rot'], 2)} Rotationen (zusammen {de(rl['splay'] + rl['splay_rot'], 2)}) gegen AVL {de(rl['avl'], 2)}")
    t = ACC["zeitliche Nähe q = 0,9, w = 8"]
    has(f"Splay {de(t['splay'], 2)} und {de(t['splay_rot'], 2)} Rotationen (zusammen {de(t['splay'] + t['splay_rot'], 2)}) gegen AVL {de(t['avl'], 2)} und Optimum {de(t['optimum'], 2)}")


def test_count_of_cells_where_splay_is_below_avl():
    total, below_c, below_ct = ev.count_splay_below_avl(ACC)
    assert total == 10
    has(f"Splay unter AVL in {below_c} (nur Vergleiche), in {below_ct} (Vergleiche + Rotationen)")
    has(f"In Vergleichen liegt Splay unter AVL in {below_c} von {total} Zugriffsmustern, in Vergleichen + Rotationen nur in {below_ct}")
    assert (below_c, below_ct) == (7, 4)


# ---------------------------------------------------------------- Experiment 5
def _final(n, regel):
    b = DEL[str(n)]
    r = b["regeln"][regel]
    return r["mean"][-1], r["se"][-1], b["referenz"]


def test_delete_fixed_successor_rule_numbers():
    teile, abst = [], []
    for n in (64, 128, 256, 512):
        m, s, ref = _final(n, "nachfolger")
        teile.append(f"{de(m, 2)} ± {de(s, 2)} ({'exakt ' if n == 64 else ''}{de(ref, 2)})")
        abst.append(pct((m / ref - 1) * 100))
    has("; ".join(teile))
    has("; ".join(abst))
    assert DEL["64"]["folgen"] == 40
    has(f"({abst[0]}, 40 Folgen)")
    has(f"({abst[2]} und {abst[3]})")


def test_delete_marks_match_the_readme_statement_about_when_the_numbers_are_taken():
    b = {n: DEL[str(n)] for n in (64, 128, 256, 512)}
    assert b[64]["faktoren"][-1] == 16 and b[128]["faktoren"][-1] == 16 and b[256]["faktoren"][-1] == 8 and b[512]["faktoren"][-1] == 4
    has("nach 16 n² Runden (n = 64) bzw. 8 n² (128, 256) bzw. 4 n² (512)")


def test_delete_coin_flip_and_treap_numbers():
    coin, treap = [], []
    for n in (64, 128, 256, 512):
        m, _s, ref = _final(n, "muenzwurf")
        coin.append(m)
        assert 0.11 <= 1 - m / ref <= 0.14
        t, _s, ref = _final(n, "treap")
        treap.append(t)
        assert abs(t / ref - 1) <= 0.03
    has("; ".join(de(x, 2) for x in coin) + ": in allen vier Größen 11 bis 14 % unter dem Zufallsbaum")
    has("; ".join(de(x, 2) for x in treap) + ": um höchstens 3 % neben dem Zufallsbaum")


def test_delete_n512_path_is_not_monotone():
    r = DEL["512"]["regeln"]["nachfolger"]["mean"]
    assert DEL["512"]["faktoren"][:3] == [0, 0.25, 1]
    has(f"nach 0,25 n² Runden auf {de(r[1], 2)}, steigt nach n² auf {de(r[2], 2)}")
    assert r[1] < r[0] and r[2] > r[1]


# ---------------------------------------------------------------- Behauptungen der Texte
def test_numbers_in_the_corrections_about_treap_and_red_black():
    z = O2["zufällig"]
    has(f"({de(z['treap']['height'], 1)} gegen {de(z['naiv']['height'], 1)} für den naiven Baum, n = 2000)")
    has(f"nicht die von AVL ({de(z['avl']['height'], 1)})")


def test_the_two_red_black_methods_differ_for_ascending_1_to_7():
    h = ev.hand_example()
    assert (h["rb"]["height"], h["rb_okasaki"]["height"]) == (3, 2)
    has("aufsteigend 1 bis 7: Höhe 3 gegen 2")


def test_handwerte_of_the_knuth_dp_in_the_readme():
    has("w = (1; 1; 1; 3; 6; 8)/20 (Optimum 39/20, vollständiger Baum 51/20)")


def test_every_number_with_a_percent_or_comparison_sign_has_its_basis_named():
    """Jede Prozentangabe zum Löschen und zu den Vertauschungen nennt die Basis (Zufallsbaum)."""
    for zeile in README.splitlines():
        if re.search(r"[+−]\d+,\d %", zeile) and ("Löschen" in zeile or "Abstand" in zeile or "Vertauschungen" in zeile):
            assert "Basis: Zufallsbaum" in zeile or "Zufallsbaum" in zeile, zeile[:80]


def test_the_readme_has_the_required_sections_and_no_forbidden_words():
    for abschnitt in ("## Warum dieses Problem", "## Modell", "## Methodik", "## Befunde (gemessen, keine Behauptungen)", "## Befunde und Korrekturen", "## Ehrliche Grenzen", "## Verifikation",
                      "## Dateistruktur", "## Bewusst nicht umgesetzt", "## Lokal ausführen", "## Tests ausführen"):
        has(abschnitt)
    assert not re.search(r"\b(trägt|tragen|tragend\w*)\b", README)
    for wort in ("Schwanz", "Saatwert", "läuft lokal", "TODO", "geplant", "folgt"):
        assert wort not in README, wort
    has("github.com/sebastianhanisch-net/suchbaeume-gleichgewicht-demo")
    has("sebastianhanisch-suchbaeume-gleichgewicht-demo")
