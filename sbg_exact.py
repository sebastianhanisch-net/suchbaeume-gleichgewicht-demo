"""Exakte Größen des zufälligen Suchbaums (gleichverteilte Einfügereihenfolge) und die Vergleichsgrößen dazu.

Zufallsbaum = Suchbaum aus n paarweise verschiedenen Schlüsseln, eingefügt in gleichverteilt zufälliger Reihenfolge (nicht der zufällige rekursive Baum und nicht der
gleichverteilte beschriftete Baum anderer Demos: dieselbe Wortmarke, andere Verteilung, andere Höhe). Tiefe: Wurzel = 0; Höhe in Kanten; H_0 = -1.

* Mittlere Tiefe: Summe der Tiefen I(n) = 2 (n + 1) H_n - 4 n (H_n harmonische Zahl); I(n) = n - 1 + (2/n) (I(0) + ... + I(n-1)).
* Höhenverteilung: P(H_m <= h) = (1/m) * Summe_k P(H_{k-1} <= h-1) P(H_{m-k} <= h-1) für m >= 1 (die Wurzel ist der k-te Schlüssel, gleichverteilt), Anfang P(H_0 <= -1) = 1.
  Je Stufe h eine Faltung; sie läuft per FFT (numpy). Für n bis 4 000 live in unter einer Sekunde, bis 131 072 in `tools/sbg_make_tables.py` eingefroren.
  Bei N = 2^19 verfälscht Rauschen der FFT die Streuung (gemessen in der Vormessung), darum endet die Tabelle bei 131 072.
* Vergleichsgrößen: optimale Tiefensumme (vollständiger Baum) Summe floor(log2 k); größter AVL-Baum (Mindestknotenzahl N(h) = N(h-1) + N(h-2) + 1);
  Rot-Schwarz-Schranke 2 log2(n+1) - 1 in Kanten der Knoten (Demaine und Leiserson, MIT 6.046J, Vorlesung 10; die Demo prüft sie nur an Instanzen)."""

import math
from fractions import Fraction

import numpy as np

# Abbruch der Stufen: das Rauschen der FFT hält 1 - P bei etwa 1e-14 fest (gemessen), der Rest unter 1e-10 ändert E[H] um weniger als 1e-8; die Höhe liegt
# für jedes n dieser Demo (bis 131 072) weit unter MAX_LEVEL (4,3 ln n ist rund 50).
STOP_TAIL = 1e-10
MAX_LEVEL = 400


def harmonic(n: int) -> float:
    """H_n = 1 + 1/2 + ... + 1/n, von klein nach groß addiert."""
    total = 0.0
    for k in range(1, n + 1):
        total += 1.0 / k
    return total


def random_depth_sum(n: int) -> float:
    """Erwartete Summe der Tiefen des Zufallsbaums: 2 (n + 1) H_n - 4 n (Wurzel = 0)."""
    if n < 1:
        return 0.0
    return 2.0 * (n + 1) * harmonic(n) - 4.0 * n


def random_depth_sum_exact(n: int) -> Fraction:
    """Dasselbe in Brüchen (für die Handrechnung und kleine n)."""
    h = sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0))
    return 2 * (n + 1) * h - 4 * n


def random_mean_depth(n: int) -> float:
    """Mittlere Tiefe des Zufallsbaums, Wurzel = 0: 2 (1 + 1/n) H_n - 4."""
    return random_depth_sum(n) / n


def optimal_depth_sum(n: int) -> int:
    """Kleinste Tiefensumme eines binären Baums mit n Knoten: Summe floor(log2 k), k = 1..n (vollständiger Baum, Wurzel = 0)."""
    return sum(k.bit_length() - 1 for k in range(1, n + 1))


def optimal_mean_depth(n: int) -> float:
    return optimal_depth_sum(n) / n


def optimal_height(n: int) -> int:
    """Kleinste mögliche Höhe (Kanten) eines Baums mit n >= 1 Knoten: floor(log2 n)."""
    return n.bit_length() - 1


def avl_min_nodes(h: int) -> int:
    """Kleinste Knotenzahl eines AVL-Baums der Höhe h (Kanten): N(0) = 1, N(1) = 2, N(h) = N(h-1) + N(h-2) + 1."""
    a, b = 1, 2
    if h == 0:
        return a
    for _ in range(h - 1):
        a, b = b, a + b + 1
    return b


def avl_max_height(n: int) -> int:
    """Größte Höhe (Kanten), die ein AVL-Baum mit n >= 1 Knoten haben kann."""
    h = 0
    while avl_min_nodes(h + 1) <= n:
        h += 1
    return h


def rb_height_bound(n: int) -> float:
    """Schranke der Höhe (Kanten der Knoten) eines Rot-Schwarz-Baums: 2 log2(n+1) - 1. Nach Demaine und Leiserson (MIT 6.046J, Vorlesung 10), hier nur an Instanzen geprüft."""
    return 2.0 * math.log2(n + 1) - 1.0


def _level_arrays(top: int):
    """Erzeugt (h, P) mit P[m] = P(H_m <= h) für m = 0..top, h = 0, 1, 2, ... (Stufe h = -1 ist der Anfang). Die Faltung nutzt nur die Indizes 0..top-1."""
    p = np.zeros(top + 1)
    p[0] = 1.0
    size = 1
    while size < max(2 * top - 1, 1):
        size *= 2
    divisor = np.arange(1, top + 1, dtype=float)
    h = -1
    while True:
        h += 1
        a = p[:top]
        f = np.fft.rfft(a, size)
        conv = np.fft.irfft(f * f, size)[:top]
        new = np.empty(top + 1)
        new[0] = 1.0
        new[1:] = np.clip(conv / divisor, 0.0, 1.0)
        p = new
        yield h, p


def height_moments(top: int):
    """Erwartungswert und Standardabweichung der Höhe des Zufallsbaums für alle n = 1..top: Rückgabe (E, SD) als Arrays der Länge top + 1 (Index 0 ungenutzt, 0.0).
    E[H] = Summe_{h >= 0} P(H > h), E[H^2] = Summe (2h + 1) P(H > h)."""
    if top < 1:
        raise ValueError("top >= 1")
    e1 = np.zeros(top + 1)
    e2 = np.zeros(top + 1)
    for h, p in _level_arrays(top):
        tail = 1.0 - p
        tail[0] = 0.0
        e1 += tail
        e2 += (2 * h + 1) * tail
        if tail[top] < STOP_TAIL or h > MAX_LEVEL:
            break
    sd = np.sqrt(np.maximum(e2 - e1 * e1, 0.0))
    return e1, sd


def height_pmf(n: int):
    """Wahrscheinlichkeiten P(H = h) für h = 0, 1, ... des Zufallsbaums mit n >= 1 Knoten (Liste, Summe 1 bis auf FFT-Rauschen)."""
    if n < 1:
        raise ValueError("n >= 1")
    prev = 0.0
    out = []
    for h, p in _level_arrays(n):
        out.append(float(p[n]) - prev)
        prev = float(p[n])
        if 1.0 - p[n] < STOP_TAIL or h > MAX_LEVEL:
            break
    return out


def height_pmf_exact(n: int):
    """P(H_n = h) in Brüchen (nur für kleine n, Gegenprobe: die Rekursion ohne FFT)."""
    zero = [Fraction(1)] + [Fraction(0)] * n
    levels = [zero]
    while True:
        prev = levels[-1]
        cur = [Fraction(1)] + [sum((prev[k - 1] * prev[m - k] for k in range(1, m + 1)), Fraction(0)) / m for m in range(1, n + 1)]
        levels.append(cur)
        if cur[n] == 1:
            break
    probs = []
    previous = levels[0][n]                    # P(H_n <= -1) = 0 für n >= 1
    for lev in levels[1:]:
        probs.append(lev[n] - previous)
        previous = lev[n]
    return probs


def quicksort_comparisons(a) -> int:
    """Vergleiche von Quicksort mit dem ersten Element als Pivot (jedes andere Element wird einmal mit dem Pivot verglichen); gleich der Tiefensumme des Suchbaums der Folge."""
    total = 0
    stack = [list(a)]
    while stack:
        part = stack.pop()
        if len(part) <= 1:
            continue
        pivot = part[0]
        small = [x for x in part[1:] if x < pivot]
        large = [x for x in part[1:] if x > pivot]
        total += len(part) - 1
        stack.append(small)
        stack.append(large)
    return total
