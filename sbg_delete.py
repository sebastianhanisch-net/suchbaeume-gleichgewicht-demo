"""Löschen als benannte Falle: bleibt ein zufälliger Suchbaum zufällig, wenn man Schlüssel löscht und neue einfügt?

Ablauf einer Runde: einen gleichverteilt gewählten vorhandenen Schlüssel löschen, einen neuen gleichverteilten Schlüssel (Gleitkommazahl in [0, 1)) einfügen; n bleibt konstant.
Anfang: n zufällige Schlüssel in zufälliger Reihenfolge, also ein Zufallsbaum. Löschregeln: „nachfolger“ (Hibbard mit Knuths Änderung: ein Knoten mit zwei Kindern wird immer durch seinen Nachfolger
ersetzt, bei nur einem Kind rückt dieses nach), „muenzwurf“ (Nachfolger oder Vorgänger je mit Wahrscheinlichkeit 1/2), „treap“ (Rotieren nach unten; jedes Einfügen bekommt eine frische Priorität).
Gemessen wird die mittlere Tiefe (Wurzel = 0) nach r Runden; Referenz ist der exakte Zufallsbaum 2 (1 + 1/n) H_n - 4.
Der Treap bleibt per Konstruktion ein Zufallsbaum (Form = Cartesian Tree zufälliger Prioritäten): das ist kein Messbefund, sondern die Kontrolle der Messung.
Bekannt aus der Literatur (Culberson und Evans 1994, Einleitung gelesen; die dort genannten älteren Messungen nicht): Löschen mit fester Regel verändert die Verteilung. Hier wird nur gemessen."""

from sbg_exact import random_mean_depth
from sbg_rng import SplitMix64
from sbg_trees import NaiveTree, Treap

REGELN = ("nachfolger", "muenzwurf", "treap")
REGEL_NAMEN = {"nachfolger": "immer Nachfolger", "muenzwurf": "Münzwurf Nachfolger/Vorgänger", "treap": "Treap (frische Priorität)"}


def start(regel, n, seed):
    """Zufallsbaum mit n Schlüsseln und die Liste der lebenden Schlüssel; Rückgabe (Baum, lebende Schlüssel, Generator)."""
    rng = SplitMix64(seed)
    tree = Treap(SplitMix64(seed + 500_000)) if regel == "treap" else NaiveTree()
    alive = []
    for _ in range(n):
        k = rng.random()
        tree.insert(k)
        alive.append(k)
    return tree, alive, rng


def runde(tree, alive, rng, regel):
    """Eine Runde: zufälligen lebenden Schlüssel löschen, neuen zufälligen einfügen."""
    i = rng.below(len(alive))
    k = alive[i]
    if regel == "treap":
        tree.delete(k)
    else:
        tree.delete(k, regel, rng)
    k2 = rng.random()
    tree.insert(k2)
    alive[i] = k2


def verlauf(regel, n, marken, seed):
    """Eine Folge: mittlere Tiefe (Wurzel 0) nach den Runden in `marken` (aufsteigend, darf 0 enthalten)."""
    tree, alive, rng = start(regel, n, seed)
    done = 0
    out = []
    for m in marken:
        while done < m:
            runde(tree, alive, rng, regel)
            done += 1
        total, _h, _c = tree.depth_stats()
        out.append(total / n)
    return out


def referenz(n):
    """Mittlere Tiefe des exakten Zufallsbaums mit n Knoten."""
    return random_mean_depth(n)
