"""Unabhängige Vergleichsfassungen der Bäume (Tupel, rekursiv, Knotenobjekte mit Sentinel): ein anderer Rechenweg als `sbg_trees.py` (Elternzeiger in Listen).

Die Fassungen sind Kopien aus den Handbeispielen des Plans (handbeispiele_B6.py, dort mit eigenen Handwert-Prüfungen); die Handwerte stehen hier in tests/test_hand.py noch einmal.
Kein Import aus anderen Demos oder aus dem Planungsordner."""

import math
from fractions import Fraction

R_, B_ = 0, 1   # Farben der Vergleichsfassungen (rot = 0, schwarz = 1); nur innerhalb dieser Datei


# ---------------------------------------------------------------- einfacher Suchbaum als Tupel (Schlüssel, links, rechts)
def bst_ins(t, k):
    if t is None:
        return (k, None, None)
    if k < t[0]:
        return (t[0], bst_ins(t[1], k), t[2])
    return (t[0], t[1], bst_ins(t[2], k))


def bst_build(folge):
    t = None
    for k in folge:
        t = bst_ins(t, k)
    return t


def groesse(t):
    return 0 if t is None else 1 + groesse(t[1]) + groesse(t[2])


def hoehe(t):
    return -1 if t is None else 1 + max(hoehe(t[1]), hoehe(t[2]))


def tiefensumme(t, d=0):
    return 0 if t is None else d + tiefensumme(t[1], d + 1) + tiefensumme(t[2], d + 1)


def alle_groessen(t):
    if t is None:
        return []
    return [groesse(t)] + alle_groessen(t[1]) + alle_groessen(t[2])


def inorder(t):
    return [] if t is None else inorder(t[1]) + [t[0]] + inorder(t[2])


def harmonic(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))


# ---------------------------------------------------------------- Treap (Tupel (Schlüssel, Priorität, links, rechts), kleinere Priorität näher an der Wurzel)
def tr_ins_rot(t, k, pr, cnt):
    if t is None:
        return (k, pr, None, None)
    if k < t[0]:
        l = tr_ins_rot(t[2], k, pr, cnt)
        t = (t[0], t[1], l, t[3])
        if l[1] < t[1]:
            cnt[0] += 1
            return (l[0], l[1], l[2], (t[0], t[1], l[3], t[3]))
        return t
    r = tr_ins_rot(t[3], k, pr, cnt)
    t = (t[0], t[1], t[2], r)
    if r[1] < t[1]:
        cnt[0] += 1
        return (r[0], r[1], (t[0], t[1], t[2], r[2]), r[3])
    return t


def tr_ohne_prio(t):
    return None if t is None else (t[0], tr_ohne_prio(t[2]), tr_ohne_prio(t[3]))


# ---------------------------------------------------------------- AVL (Tupel (Schlüssel, links, rechts, Höhe in Knoten))
def ah(t):
    return t[3] if t else 0


def amk(k, l, r):
    return (k, l, r, 1 + max(ah(l), ah(r)))


def arr(t):
    k, l, r, _ = t
    lk, ll, lr, _ = l
    return amk(lk, ll, amk(k, lr, r))


def arl(t):
    k, l, r, _ = t
    rk, rl, rr, _ = r
    return amk(rk, amk(k, l, rl), rr)


def avl_ins(t, k, cnt):
    if t is None:
        return amk(k, None, None)
    key, l, r, _ = t
    if k < key:
        l = avl_ins(l, k, cnt)
    else:
        r = avl_ins(r, k, cnt)
    b = ah(l) - ah(r)
    if b > 1:
        if ah(l[1]) < ah(l[2]):
            l = arl(l)
            cnt[0] += 1
        cnt[0] += 1
        return arr(amk(key, l, r))
    if b < -1:
        if ah(r[2]) < ah(r[1]):
            r = arr(r)
            cnt[0] += 1
        cnt[0] += 1
        return arl(amk(key, l, r))
    return amk(key, l, r)


def avl_form(t):
    return None if t is None else (t[0], avl_form(t[1]), avl_form(t[2]))


def avl_ok(t):
    if t is None:
        return True
    return abs(ah(t[1]) - ah(t[2])) <= 1 and avl_ok(t[1]) and avl_ok(t[2]) and t[3] == 1 + max(ah(t[1]), ah(t[2]))


def avl_max_hoehen_aus_definition(n_max):
    """Größte AVL-Höhe (Kanten) je n bis n_max aus der Definition (Menge der möglichen Höhen), nicht aus der Fibonacci-Rechnung."""
    mengen = {0: {0}}
    for n in range(1, n_max + 1):
        mengen[n] = {1 + max(a, b) for k in range(n) for a in mengen[k] for b in mengen[n - 1 - k] if abs(a - b) <= 1}
    return {n: max(mengen[n]) - 1 for n in range(1, n_max + 1)}


# ---------------------------------------------------------------- Rot-Schwarz, Lehrbuch (Cormen, Leiserson, Rivest, Stein), Knotenobjekte mit Sentinel
class Kn:
    __slots__ = ("key", "c", "l", "r", "p")

    def __init__(self, key, c):
        self.key, self.c = key, c
        self.l = self.r = self.p = None


class CLRS:
    def __init__(self):
        self.nil = Kn(None, B_)
        self.nil.l = self.nil.r = self.nil.p = self.nil
        self.root = self.nil
        self.rot = 0
        self.fall1 = 0
        self.fall23 = 0
        self.root_schwarz = 0

    def left_rotate(self, x):
        y = x.r
        x.r = y.l
        if y.l is not self.nil:
            y.l.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.l:
            x.p.l = y
        else:
            x.p.r = y
        y.l = x
        x.p = y
        self.rot += 1

    def right_rotate(self, x):
        y = x.l
        x.l = y.r
        if y.r is not self.nil:
            y.r.p = x
        y.p = x.p
        if x.p is self.nil:
            self.root = y
        elif x is x.p.r:
            x.p.r = y
        else:
            x.p.l = y
        y.r = x
        x.p = y
        self.rot += 1

    def insert(self, key):
        z = Kn(key, R_)
        y = self.nil
        x = self.root
        while x is not self.nil:
            y = x
            x = x.l if key < x.key else x.r
        z.p = y
        if y is self.nil:
            self.root = z
        elif key < y.key:
            y.l = z
        else:
            y.r = z
        z.l = z.r = self.nil
        while z.p.c == R_:
            if z.p is z.p.p.l:
                y = z.p.p.r
                if y.c == R_:
                    z.p.c = B_
                    y.c = B_
                    z.p.p.c = R_
                    z = z.p.p
                    self.fall1 += 1
                else:
                    if z is z.p.r:
                        z = z.p
                        self.left_rotate(z)
                    z.p.c = B_
                    z.p.p.c = R_
                    self.fall23 += 1
                    self.right_rotate(z.p.p)
            else:
                y = z.p.p.l
                if y.c == R_:
                    z.p.c = B_
                    y.c = B_
                    z.p.p.c = R_
                    z = z.p.p
                    self.fall1 += 1
                else:
                    if z is z.p.l:
                        z = z.p
                        self.right_rotate(z)
                    z.p.c = B_
                    z.p.p.c = R_
                    self.fall23 += 1
                    self.left_rotate(z.p.p)
        if self.root.c == R_:
            self.root_schwarz += 1
        self.root.c = B_

    def umfaerbungen(self):
        """Knoten, deren Farbe wechselt: Fall 1 färbt drei Knoten um, Fall 2/3 zwei (Vater schwarz, Großvater rot), dazu die rote Wurzel."""
        return 3 * self.fall1 + 2 * self.fall23 + self.root_schwarz

    def als_form(self, x=None):
        """Form ohne Farben: (Schlüssel, links, rechts)."""
        if x is None:
            x = self.root
        if x is self.nil:
            return None
        return (x.key, self.als_form(x.l), self.als_form(x.r))

    def als_tupel(self, x=None):
        """Mit Farben (Schwarz = 1, rot = 0): (Farbe, links, Schlüssel, rechts)."""
        if x is None:
            x = self.root
        if x is self.nil:
            return None
        return (x.c, self.als_tupel(x.l), x.key, self.als_tupel(x.r))


def rb_hoehe(t):
    return -1 if t is None else 1 + max(rb_hoehe(t[1]), rb_hoehe(t[3]))


def rb_tiefensumme(t, d=0):
    return 0 if t is None else d + rb_tiefensumme(t[1], d + 1) + rb_tiefensumme(t[3], d + 1)


def rb_ok(t):
    def bh(s):
        if s is None:
            return 1
        a = bh(s[1])
        b = bh(s[3])
        if a < 0 or b < 0 or a != b:
            return -1
        if s[0] == R_ and ((s[1] is not None and s[1][0] == R_) or (s[3] is not None and s[3][0] == R_)):
            return -1
        return a + (1 if s[0] == B_ else 0)

    return t is None or (t[0] == B_ and bh(t) > 0)


def rb_form(t):
    return None if t is None else (t[2], rb_form(t[1]), rb_form(t[3]))


# ---------------------------------------------------------------- Rot-Schwarz nach Okasaki (funktional), Tupel (Farbe, links, Schlüssel, rechts)
def bal(c, l, k, r):
    if c == B_:
        if l is not None and l[0] == R_:
            if l[1] is not None and l[1][0] == R_:
                a, x, b, y, c2 = l[1][1], l[1][2], l[1][3], l[2], l[3]
                return (R_, (B_, a, x, b), y, (B_, c2, k, r))
            if l[3] is not None and l[3][0] == R_:
                a, x, b, y, c2 = l[1], l[2], l[3][1], l[3][2], l[3][3]
                return (R_, (B_, a, x, b), y, (B_, c2, k, r))
        if r is not None and r[0] == R_:
            if r[1] is not None and r[1][0] == R_:
                b, y, c2, z, d = r[1][1], r[1][2], r[1][3], r[2], r[3]
                return (R_, (B_, l, k, b), y, (B_, c2, z, d))
            if r[3] is not None and r[3][0] == R_:
                b, y, c2, z, d = r[1], r[2], r[3][1], r[3][2], r[3][3]
                return (R_, (B_, l, k, b), y, (B_, c2, z, d))
    return (c, l, k, r)


def rb_ins(t, x):
    def ins(s):
        if s is None:
            return (R_, None, x, None)
        c, l, k, r = s
        if x < k:
            return bal(c, ins(l), k, r)
        return bal(c, l, k, ins(r))

    s = ins(t)
    return (B_, s[1], s[2], s[3])


def rb_ins_fehler(t, x):
    """Okasaki ohne den vierten Fall (rechts-rechts): absichtlicher Fehler für den Fehlertest."""
    def bal2(c, l, k, r):
        if c == B_ and r is not None and r[0] == R_ and r[3] is not None and r[3][0] == R_:
            return (c, l, k, r)
        return bal(c, l, k, r)

    def ins(s):
        if s is None:
            return (R_, None, x, None)
        c, l, k, r = s
        if x < k:
            return bal2(c, ins(l), k, r)
        return bal2(c, l, k, ins(r))

    s = ins(t)
    return (B_, s[1], s[2], s[3])


def avl_ins_fehler(t, k):
    """AVL ohne Doppelrotation: absichtlicher Fehler für den Fehlertest."""
    if t is None:
        return amk(k, None, None)
    key, l, r, _ = t
    if k < key:
        l = avl_ins_fehler(l, k)
    else:
        r = avl_ins_fehler(r, k)
    b = ah(l) - ah(r)
    if b > 1:
        return arr(amk(key, l, r))
    if b < -1:
        return arl(amk(key, l, r))
    return amk(key, l, r)


# ---------------------------------------------------------------- Splay (funktional, Pfad von unten abgearbeitet)
def splay_pfad(t, k):
    """(neuer Baum, Rotationen, Vergleiche); k muss im Baum sein."""
    anc = []
    cur = t
    comps = 0
    while True:
        comps += 1
        if k == cur[0]:
            break
        if k < cur[0]:
            anc.append((cur[0], cur[2], "L"))
            cur = cur[1]
        else:
            anc.append((cur[0], cur[1], "R"))
            cur = cur[2]
    x = cur
    rot = 0
    pending = list(anc)
    while pending:
        if len(pending) == 1:
            kp, sp, dp = pending.pop()
            rot += 1
            x = (x[0], x[1], (kp, x[2], sp)) if dp == "L" else (x[0], (kp, sp, x[1]), x[2])
            continue
        kp, sp, dp = pending.pop()
        kg, sg, dg = pending.pop()
        rot += 2
        if dp == "L" and dg == "L":
            x = (x[0], x[1], (kp, x[2], (kg, sp, sg)))
        elif dp == "R" and dg == "R":
            x = (x[0], (kp, (kg, sg, sp), x[1]), x[2])
        elif dp == "R" and dg == "L":
            x = (x[0], (kp, sp, x[1]), (kg, x[2], sg))
        else:
            x = (x[0], (kg, sg, x[1]), (kp, x[2], sp))
    return x, rot, comps


def splay_einfuegen(t, k):
    t = bst_ins(t, k)
    t2, rot, comps = splay_pfad(t, k)
    return t2, rot, comps - 1


def knoten_gewichte(t):
    if t is None:
        return []
    return [(t[0], groesse(t))] + knoten_gewichte(t[1]) + knoten_gewichte(t[2])


def potential(t):
    return sum(math.log2(s) for _k, s in knoten_gewichte(t))


# ---------------------------------------------------------------- Löschen nach Hibbard (Tupel)
def bst_min(t):
    while t[1] is not None:
        t = t[1]
    return t[0]


def bst_max(t):
    while t[2] is not None:
        t = t[2]
    return t[0]


def bst_del(t, k, modus):
    """Hibbard-Löschen im Tupelbaum; modus „succ“ (Nachfolger) oder „pred“ (Vorgänger)."""
    if k < t[0]:
        return (t[0], bst_del(t[1], k, modus), t[2])
    if k > t[0]:
        return (t[0], t[1], bst_del(t[2], k, modus))
    if t[1] is None:
        return t[2]
    if t[2] is None:
        return t[1]
    if modus == "succ":
        s = bst_min(t[2])
        return (s, t[1], bst_del(t[2], s, modus))
    s = bst_max(t[1])
    return (s, bst_del(t[1], s, modus), t[2])


# ---------------------------------------------------------------- Quicksort
def quicksort_vergleiche(a):
    """Vergleiche des Quicksort mit dem ersten Element als Pivot (Elemente paarweise verschieden)."""
    if len(a) <= 1:
        return 0
    p = a[0]
    kleiner = [x for x in a[1:] if x < p]
    groesser = [x for x in a[1:] if x > p]
    return len(a) - 1 + quicksort_vergleiche(kleiner) + quicksort_vergleiche(groesser)


# ---------------------------------------------------------------- statisch optimaler Suchbaum: Aufzählung aller Formen
def alle_formen(lo, hi):
    """Alle Suchbaumformen auf den Schlüsseln lo..hi-1 als Tuples der Tiefen je Schlüssel (wie Wurzel = 0)."""
    if lo >= hi:
        return [()]
    out = []
    for r in range(lo, hi):
        for a in alle_formen(lo, r):
            for b in alle_formen(r + 1, hi):
                out.append(tuple(d + 1 for d in a) + (0,) + tuple(d + 1 for d in b))
    return out


def opt_enum(w):
    """Kleinste erwartete Zahl Vergleiche (Tiefe + 1) über alle Formen; Gewichte als Fraction oder int."""
    return min(sum(wi * (d + 1) for wi, d in zip(w, f)) for f in alle_formen(0, len(w)))
