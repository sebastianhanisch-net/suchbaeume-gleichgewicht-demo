"""Erzeugt und prüft data/sbg_tables.json (eingefrorene Messungen der App).

    <python> -X utf8 -B tools/sbg_make_tables.py                    alle Blöcke rechnen und schreiben (einige Minuten)
    <python> -X utf8 -B tools/sbg_make_tables.py --only exact access  nur diese Blöcke neu rechnen, den Rest der Datei behalten
    <python> -X utf8 -B tools/sbg_make_tables.py --check            alles neu rechnen und mit der Datei vergleichen (Exit 1 bei Abweichung)
    <python> -X utf8 -B tools/sbg_make_tables.py --check --only exact

Blöcke: exact (Höhenverteilung des Zufallsbaums, FFT), order_table (n = 2 000), order_big (n = 20 000), disorder (Experiment 2), access (Experiment 4), delete (Experiment 5).
Entscheidungskriterien stehen vor dem Lauf fest (README, Abschnitt „Befunde und Korrekturen“): eine Aussage der Vormessung, die diese Läufe nicht reproduzieren, wird geändert, nicht die Messung.
Toleranz beim Vergleich: relativ 1e-9 (reine Python-Rechnung mit SplitMix64), 1e-7 für den FFT-Block. Wanduhrzeit wird nie gemessen oder geprüft."""

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import sbg_tables as T  # noqa: E402

TOLERANZ = {"exact": 1e-7}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="neu rechnen und mit data/sbg_tables.json vergleichen")
    ap.add_argument("--only", nargs="+", choices=list(T.BLOCKS), help="nur diese Blöcke")
    args = ap.parse_args(argv)
    names = args.only or list(T.BLOCKS)
    old = T.load() if T.PATH.exists() else {}
    bad = 0
    new = {}
    for name in names:
        t0 = time.time()
        new[name] = T.BLOCKS[name]()
        print(f"{name}: {time.time() - t0:.1f} s", flush=True)
        if args.check:
            if name not in old:
                print(f"  FEHLT in der Datei: {name}")
                bad += 1
                continue
            diffs = T.differences(old[name], new[name], rel=TOLERANZ.get(name, 1e-9))
            for d in diffs[:20]:
                print("  ABWEICHUNG", d)
            if diffs:
                print(f"  {len(diffs)} Abweichungen in {name}")
                bad += 1
    if args.check:
        print(f"GESAMT: {len(names)} Blöcke geprüft, {bad} mit Abweichung")
        return 1 if bad else 0
    merged = {k: v for k, v in old.items() if k != "version"}
    merged.update(new)
    T.save(merged)
    print(f"geschrieben: {T.PATH} ({', '.join(names)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
