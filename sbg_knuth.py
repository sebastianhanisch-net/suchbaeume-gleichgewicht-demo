"""Statisch optimaler Suchbaum (Knuth-DP, nur erfolgreiche Suchen): eigene Kopie der Einheiten aus `huffman-demo/huf_bst.py` (Stück B5, Besitzer des DP).

Kopie unverändert bis auf den Kopf: `prefix_sums`, `knuth_dp`, `chooser_voll`, `chooser_optimal`, `tree_by_chooser`, `cost_of_tree`. Die Repos sind getrennt, ein Kopier-Test gegen die Quelle
läuft hier nicht; geprüft wird gegen die Handwerte des Besitzers (w = (1, 1, 1, 3, 6, 8) / 20: Optimum 39/20, vollständiger Baum 51/20) und gegen die Aufzählung aller Suchbäume.
Einheit der Kosten: erwartete Zahl besuchter Knoten je erfolgreicher Suche (Wurzel = 1; Vergleiche je erfolgreicher Suche = Tiefe + 1 mit Wurzel 0).
Aufwand in Kandidatenwurzeln (geprüfte Wurzeln r je Teilintervall), eine eigene Einheit.

Gleitkomma-Reihenfolge: `e[i][j] = best + (pre[j] - pre[i-1])`, Summen von links nach rechts. Sie ist festgeschrieben, weil die Gleichstände zwischen
Kandidatenwurzeln (und damit die Schrittzahlen) an der Reihenfolge der Rundungen hängen (tests/test_knuth.py)."""


def prefix_sums(p) -> list:
    """pre[0] = 0, pre[i + 1] = p[0] + ... + p[i], von links nach rechts addiert."""
    pre = [0 * p[0]]
    for x in p:
        pre.append(pre[-1] + x)
    return pre


def knuth_dp(p):
    """Optimaler Suchbaum nach Knuth (1971) mit Wurzelmonotonie root[i][j-1] <= root[i][j] <= root[i+1][j]: Rückgabe (Kosten, root, Kandidatenwurzeln).
    Schlüssel 1-basiert in den Tabellen: root[i][j] ist die Wurzel (1..n) des besten Baums auf den Schlüsseln i..j. Bei Gleichstand gewinnt die kleinste Wurzel."""
    n = len(p)
    if n < 1:
        raise ValueError("n >= 1")
    pre = prefix_sums(p)
    zero = 0 * p[0]
    e = [[zero] * (n + 2) for _ in range(n + 2)]
    root = [[0] * (n + 2) for _ in range(n + 2)]
    steps = 0
    for i in range(1, n + 1):
        e[i][i] = p[i - 1]
        root[i][i] = i
    for length in range(2, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            lo, hi = root[i][j - 1], root[i + 1][j]
            if hi < lo:
                lo, hi = hi, lo
            best, br = None, lo
            for r in range(lo, hi + 1):
                steps += 1
                c = e[i][r - 1] + e[r + 1][j]
                if best is None or c < best:
                    best, br = c, r
            e[i][j] = best + (pre[j] - pre[i - 1])
            root[i][j] = br
    return e[1][n], root, steps


def chooser_voll(p, pre):
    """Regel „voll“: Wurzel in der Schlüsselmitte (bei gerader Schlüsselzahl die linke der beiden mittleren)."""
    return lambda i, j: (i + j) // 2


def chooser_optimal(root):
    """Wurzelwahl aus der Tabelle des Knuth-DP (0-basierte Schlüssel i..j)."""
    return lambda i, j: root[i + 1][j + 1] - 1


def tree_by_chooser(n: int, choose) -> list:
    """Baum, der durch rekursive Wurzelwahl entsteht: Liste (Schlüssel, Tiefe, Vater, Seite) in der Reihenfolge der Erzeugung; Tiefe der Wurzel = 1, Vater -1 bei der Wurzel."""
    nodes = []
    stack = [(0, n - 1, 1, -1, "")]
    while stack:
        i, j, depth, parent, side = stack.pop()
        if i > j:
            continue
        r = choose(i, j)
        nodes.append((r, depth, parent, side))
        stack.append((r + 1, j, depth + 1, r, "R"))
        stack.append((i, r - 1, depth + 1, r, "L"))
    return nodes


def cost_of_tree(p, nodes) -> float:
    """Erwartete besuchte Knoten: Summe p[Schlüssel] * Tiefe (Summe in der Reihenfolge der Knoten)."""
    total = 0 * p[0]
    for key, depth, _parent, _side in nodes:
        total += p[key] * depth
    return total


def optimal_cost(p) -> float:
    """Kosten (erwartete besuchte Knoten) des optimalen Baums."""
    return knuth_dp(p)[0]


def optimal_nodes(p) -> list:
    """Knoten des optimalen Baums: (Schlüssel, Tiefe mit Wurzel 1, Vater, Seite)."""
    _cost, root, _steps = knuth_dp(p)
    return tree_by_chooser(len(p), chooser_optimal(root))
