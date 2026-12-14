"""Ergänzung zu tests/test_app_smoke.py (Vorlage: Laden, jeder Button, jeder Schieberegler an den Rändern): stellt jeden Auswahlregler auf jeden Wert seiner Auswahl und den Zufalls-Seed auf die Ränder
und prüft, dass kein Python-Fehler auftritt (insbesondere `StreamlitDuplicateElementId` bei Diagrammen ohne eindeutiges key= und Fehler bei Reglern mit berechneten Grenzen).
Dazu die Inhalte: die Pflichtabschnitte stehen da, Splay erscheint in beiden Einheiten, jede Seite nennt erfundene Daten und keine Beratung."""

import os
import re

import pytest
from streamlit.testing.v1 import AppTest

import sbg_constants as C
import sbg_presets as P

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
REGLER_ARTEN = ("slider", "select_slider", "selectbox", "number_input")


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def _text(at) -> str:
    teile = [m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for e in at.error] + [w.value for w in at.warning] + [i.value for i in at.info] + [s.value for s in at.success]
    return "\n".join(teile)


@pytest.mark.parametrize("key", [k for k, s in P.SETTING_SPECS.items() if s.options is not None])
def test_every_option_of_every_choice_control_does_not_raise(key):
    for option in P.SETTING_SPECS[key].options:
        at = _fresh_app()
        _regler(at, key).set_value(option).run(timeout=TIMEOUT)
        assert not at.exception, (key, option, [str(e) for e in at.exception])


def test_seed_at_its_bounds_does_not_raise():
    for value in (0, C.SEED_MAX):
        at = _fresh_app()
        _regler(at, "seed").set_value(value).run(timeout=TIMEOUT)
        assert not at.exception, (value, [str(e) for e in at.exception])


@pytest.mark.parametrize("reihenfolge", list(P.SETTING_SPECS["reihenfolge"].options))
def test_every_order_at_the_smallest_and_the_largest_n_does_not_raise(reihenfolge):
    for n in (C.N_ORDER_MIN, C.N_ORDER_MAX):
        at = _fresh_app()
        _regler(at, "reihenfolge").set_value(reihenfolge)
        _regler(at, "n_order").set_value(n).run(timeout=TIMEOUT)
        assert not at.exception, (reihenfolge, n, [str(e) for e in at.exception])


def test_sections_and_required_notes_are_present():
    at = _fresh_app()
    text = _text(at)
    for pflicht in ("🔬 Experiment 1", "🔬 Experiment 2", "🔬 Experiment 3", "🔬 Experiment 4", "🔬 Experiment 5", "🚧 Wo die Annahmen enden"):
        assert any(pflicht in h.value for h in at.subheader), pflicht
    assert "📐 Mathematische Formulierung" in [e.label for e in at.expander]
    assert "erfunden" in text and "keine Beratung" in text and "Zufalls-Seed" in text
    assert not re.search(r"\b(trägt|tragen|tragend\w*)\b", text) and "Schwanz" not in text and "läuft lokal" not in text.lower()
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"


def test_splay_is_shown_in_both_units_in_the_access_table_and_the_verdict():
    at = _fresh_app()
    kopfzeilen = [str(df.value.columns.tolist()) for df in at.dataframe]
    assert any("Splay: Vergleiche" in k and "Splay: Rotationen" in k and "Splay: Vergleiche + Rotationen" in k for k in kopfzeilen)
    assert any("Vergleiche und" in m and "Rotationen je Zugriff" in m for m in [i.value for i in at.success] + [i.value for i in at.info] + [i.value for i in at.warning])


def test_every_verdict_names_its_counting_unit_and_the_basis():
    at = _fresh_app()
    verdikte = [e.value for e in at.error] + [w.value for w in at.warning] + [i.value for i in at.info] + [s.value for s in at.success]
    assert len(verdikte) >= 5
    for v in verdikte:
        assert any(wort in v for wort in ("Vergleich", "mittlere Tiefe", "Höhe")), v[:80]


def test_the_four_meanings_of_random_tree_are_named_in_the_app():
    at = _fresh_app()
    inhalt = " ".join(m.value for m in at.markdown)
    assert "vier verschiedene Verteilungen" in " ".join(e.label for e in at.expander)
    assert "Galton" in inhalt and "rekursiver Baum" in inhalt and "gleichverteilter beschrifteter Baum" in inhalt
