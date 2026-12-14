"""Einfügereihenfolgen und Zugriffsfolgen (alles erfundene Daten; Zufall nur über SplitMix64 mit eigenem Zufalls-Seed je Zweck).

Schlüssel sind die Ränge 0..n-1 (Kundennummern in aufsteigender Anlagereihenfolge heißen: aufsteigend). Zufalls-Seeds sind getrennt nach Zweck
(Reihenfolgen, Treap-Prioritäten, Zugriffsfolgen, Zuordnung Rang -> Schlüssel), siehe sbg_constants."""

import bisect
import math

REIHENFOLGEN = (
    "zufällig",
    "aufsteigend",
    "Zickzack klein/groß",
    "aufsteigend + n/10 Vertauschungen",
    "aufsteigend + n Vertauschungen",
    "Blöcke, innen zufällig",
)
# Reihenfolgen, die ohne Zufall auskommen: eine Folge genügt
DETERMINISTISCH = ("aufsteigend", "Zickzack klein/groß")


def permutation(n, rng) -> list:
    """Gleichverteilt zufällige Reihenfolge der Schlüssel 0..n-1 (Fisher-Yates mit SplitMix64)."""
    a = list(range(n))
    rng.shuffle(a)
    return a


def zickzack(n) -> list:
    """Abwechselnd der kleinste und der größte noch fehlende Schlüssel: 0, n-1, 1, n-2, ..."""
    out = []
    lo, hi = 0, n - 1
    while lo <= hi:
        out.append(lo)
        lo += 1
        if lo <= hi:
            out.append(hi)
            hi -= 1
    return out


def vertauschungen(n, s, rng) -> list:
    """Aufsteigende Folge, dann s Vertauschungen zweier gleichverteilt gezogener Positionen (dieselbe Position darf zweimal fallen)."""
    a = list(range(n))
    for _ in range(s):
        i = rng.below(n)
        j = rng.below(n)
        a[i], a[j] = a[j], a[i]
    return a


def block_size(n) -> int:
    """Blockgröße der Reihenfolge „Blöcke“: 64 ab n = 512, darunter n // 8 (mindestens 2)."""
    return 64 if n >= 512 else max(2, n // 8)


def bloecke(n, b, rng) -> list:
    """Aufsteigende Blöcke der Größe b, innerhalb jedes Blocks zufällig gemischt."""
    a = []
    for start in range(0, n, b):
        blk = list(range(start, min(n, start + b)))
        rng.shuffle(blk)
        a.extend(blk)
    return a


def reihenfolge(name, n, rng) -> list:
    """Einfügefolge der Schlüssel 0..n-1 nach dem Namen aus REIHENFOLGEN."""
    if name == "zufällig":
        return permutation(n, rng)
    if name == "aufsteigend":
        return list(range(n))
    if name == "Zickzack klein/groß":
        return zickzack(n)
    if name == "aufsteigend + n/10 Vertauschungen":
        return vertauschungen(n, max(1, n // 10), rng)
    if name == "aufsteigend + n Vertauschungen":
        return vertauschungen(n, n, rng)
    if name == "Blöcke, innen zufällig":
        return bloecke(n, block_size(n), rng)
    raise ValueError(name)


# --------------------------------------------------------------------------------------------- Zugriffsmuster
def zipf_weights(n, s2) -> list:
    """Zugriffswahrscheinlichkeiten nach Zipf, Gewicht des Rangs i ∝ 1/i^s mit s = s2 / 2 (s2 = 0..4, also s = 0; 0,5; ...; 2): ganzzahlige Potenzen und eine
    Quadratwurzel, kein C-Potenzieren (auf jeder Plattform bitgleich). Rang 1 ist der häufigste Schlüssel. Summe von links nach rechts, auf 1 normiert."""
    if not 0 <= s2 <= 4:
        raise ValueError("s2 in 0..4")
    w = []
    for i in range(1, n + 1):
        d = float(i ** (s2 // 2))
        if s2 % 2:
            d *= math.sqrt(i)
        w.append(1.0 / d)
    total = 0.0
    for x in w:
        total += x
    return [x / total for x in w]


def draw_by_weights(rng, weights, rank_to_key, m) -> list:
    """m Ziehungen: Rang nach den Gewichten (kumulierte Tabelle und Bisektion), dann der Schlüssel dieses Rangs."""
    cum = []
    acc = 0.0
    for x in weights:
        acc += x
        cum.append(acc)
    top = cum[-1]
    n = len(weights)
    return [rank_to_key[min(bisect.bisect_left(cum, rng.random() * top), n - 1)] for _ in range(m)]


def rundlaeufe(n, runden) -> list:
    """Aufsteigende Rundläufe 0, 1, ..., n-1, so oft wie `runden`."""
    return list(range(n)) * runden


def zeitliche_naehe(n, q, w, m, rng) -> list:
    """m Zugriffe: mit Wahrscheinlichkeit q wird einer der letzten w verschiedenen Schlüssel gleichverteilt wiederholt, sonst ein gleichverteilter Schlüssel."""
    folge = []
    letzte: list = []
    for _ in range(m):
        if letzte and rng.random() < q:
            k = letzte[rng.below(len(letzte))]
        else:
            k = rng.below(n)
        folge.append(k)
        if k in letzte:
            letzte.remove(k)
        letzte.append(k)
        if len(letzte) > w:
            letzte.pop(0)
    return folge
