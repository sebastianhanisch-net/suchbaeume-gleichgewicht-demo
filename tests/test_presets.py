"""Presets und Adresszeile: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Begrenzen der Werte aus der Adresszeile, mindestens ein Fall ohne Effekt."""

import pytest

import sbg_constants as C
import sbg_evaluation as ev
import sbg_presets as P
import sbg_tables as TB


def _valid(state_key, value):
    spec = P.SETTING_SPECS[state_key]
    if spec.options is not None:
        return value in spec.options
    return spec.lo <= value <= spec.hi


def _full(preset):
    return {key: preset.get(key, spec.default) for key, spec in P.SETTING_SPECS.items()}


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.SETTING_SPECS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_control_ranges():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            assert _valid(key, value), (name, key, value)


def test_defaults_are_inside_the_control_ranges():
    for key, spec in P.SETTING_SPECS.items():
        assert _valid(key, spec.default), key


def test_first_preset_is_the_default_setting():
    assert C.PRESETS[next(iter(C.PRESETS))] == {}


def test_presets_are_pairwise_different_cases():
    full = [tuple(sorted(_full(p).items())) for p in C.PRESETS.values()]
    assert len(set(full)) == len(full)


def test_setting_specs_cover_every_preset_key_and_url_params_are_unique():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    params = [s.url_param for s in P.SETTING_SPECS.values()]
    assert len(set(params)) == len(params)


def test_clean_value_clips_numbers_and_rejects_unknown_choices():
    seed = P.SETTING_SPECS["seed"]
    assert P.clean_value(seed, "99999999") == C.SEED_MAX and P.clean_value(seed, "-1") == 0 and P.clean_value(seed, "17") == 17
    assert P.clean_value(seed, "abc") is None and P.clean_value(seed, None) is None
    n = P.SETTING_SPECS["n_order"]
    assert P.clean_value(n, "100") == 100 and P.clean_value(n, "5000") == C.N_ORDER_MAX and P.clean_value(n, "1") == C.N_ORDER_MIN and P.clean_value(n, "x") is None
    ne = P.SETTING_SPECS["n_exact"]
    assert P.clean_value(ne, "1000") == 1000 and P.clean_value(ne, "1001") is None
    m = P.SETTING_SPECS["muster"]
    assert P.clean_value(m, "Zipf s = 1") == "Zipf s = 1" and P.clean_value(m, "Pareto") is None
    s = P.SETTING_SPECS["struktur"]
    assert P.clean_value(s, "avl") == "avl" and P.clean_value(s, "btree") is None


def test_every_option_list_is_non_empty_and_contains_the_default():
    for key, spec in P.SETTING_SPECS.items():
        if spec.options is not None:
            assert len(spec.options) >= 2 and spec.default in spec.options, key


def test_the_case_without_effect_exists_and_the_verdict_says_so():
    """Mindestens ein Fall ohne Effekt unter den Presets: der Treap beim Löschen (Kontrolle) und die zufällige Reihenfolge bei der mittleren Tiefe."""
    T = TB.load()
    kind, text = ev.verdict_delete(T["delete"]["256"], "treap")
    assert kind == "info" and "Kontrolle der Messung" in text
    rows = ev.order_rows("zufällig", 100, C.DEFAULT_SEED)
    kind, text = ev.verdict_order(rows, "zufällig", 100)
    assert kind == "success" and "kein Nachteil" in text
    assert "ändern sie kaum" not in C.PRESET_HELP["Zufällige Reihenfolge"] and "von 12,25 auf 9,22" in C.PRESET_HELP["Zufällige Reihenfolge"]


def test_the_other_presets_show_the_stated_directions():
    """Die Hilfetexte der Presets sind belegt: Nachfolger bei n = 512 über, bei n = 64 unter dem Zufallsbaum; Münzwurf bei n = 256 darunter."""
    T = TB.load()["delete"]
    assert ev.verdict_delete(T["512"], "nachfolger")[0] == "warning"
    assert ev.verdict_delete(T["64"], "nachfolger")[0] == "success"
    assert ev.verdict_delete(T["256"], "muenzwurf")[0] == "success"
    kind, text = ev.verdict_order(ev.order_rows("aufsteigend", 31, C.DEFAULT_SEED), "aufsteigend", 31)
    assert kind == "error"
