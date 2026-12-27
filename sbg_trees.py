"""Binäre Suchbäume mit Elternzeigern: naiv, Treap, AVL, Rot-Schwarz (Lehrbuch nach Cormen et al., Okasaki funktional) und Splay (von unten).

Zähleinheiten (nie vermischt, jede Tabelle der App nennt ihre):
  * Vergleiche = Knoten auf dem Abstiegsweg (Einfügen: Tiefe des neuen Knotens; erfolgreiche Suche: Tiefe + 1, der Treffer zählt),
  * Rotationen = Einzelrotationen (eine Doppelrotation sind 2),
  * Umfärbungen (Rot-Schwarz) = Knoten, deren Farbe wechselt (auch die Wurzel, wenn sie rot wird und wieder schwarz gefärbt wird).
Tiefe: Wurzel = 0. Höhe = größte Tiefe (Kanten); der leere Baum hat die Höhe -1. Schlüssel sind paarweise verschieden (ein doppelter Schlüssel wird abgelehnt).
Die Knoten liegen in Listen (key, L, R, P); -1 heißt „kein Knoten“. Keine Zeit-, keine Cache-Aussagen: gezählt wird nur."""

from dataclasses import dataclass

STRUKTUREN = ("naiv", "treap", "avl", "rb", "splay")
RB_VERFAHREN = ("Lehrbuch", "Okasaki")
RED, BLACK = 1, 0


class Tree:
    """Basis: Knotenlisten, Anfügen als Blatt, Rotation „x über seinen Vater“, Kennzahlen aus der Form."""

    def __init__(self):
        self.key: list = []
        self.L: list = []
        self.R: list = []
        self.P: list = []
        self.root = -1
        self.rot = 0
        self.n = 0
        self.free: list = []      # frei gewordene Plätze (Löschen und Wiedereinfügen halten die Listen kurz)

    def _new(self, k, parent):
        if self.free:
            i = self.free.pop()
            self.key[i], self.L[i], self.R[i], self.P[i] = k, -1, -1, parent
        else:
            i = len(self.key)
            self.key.append(k)
            self.L.append(-1)
            self.R.append(-1)
            self.P.append(parent)
        self.n += 1
        return i

    def attach(self, k):
        """Hängt k als Blatt an, ohne Ausgleich. Rückgabe (Knoten, Vergleiche); ein doppelter Schlüssel löst ValueError aus."""
        key, L, R = self.key, self.L, self.R
        if self.root == -1:
            self.root = self._new(k, -1)
            return self.root, 0
        x = self.root
        c = 0
        while True:
            c += 1
            kx = key[x]
            if k < kx:
                if L[x] == -1:
                    z = self._new(k, x)
                    L[x] = z
                    return z, c
                x = L[x]
            elif k > kx:
                if R[x] == -1:
                    z = self._new(k, x)
                    R[x] = z
                    return z, c
                x = R[x]
            else:
                raise ValueError(f"Schlüssel {k!r} ist schon vorhanden")

    def find(self, k):
        """Erfolgreiche Suche: Rückgabe (Knoten oder -1, Vergleiche); der Treffer zählt als Vergleich."""
        key, L, R = self.key, self.L, self.R
        x = self.root
        c = 0
        while x != -1:
            c += 1
            kx = key[x]
            if k == kx:
                return x, c
            x = L[x] if k < kx else R[x]
        return -1, c

    def rotate_up(self, x):
        """Rotation von x über seinen Vater p (Links- oder Rechtsrotation, je nach Seite); zählt eine Rotation."""
        L, R, P = self.L, self.R, self.P
        p = P[x]
        g = P[p]
        if L[p] == x:
            b = R[x]
            L[p] = b
            if b != -1:
                P[b] = p
            R[x] = p
        else:
            b = L[x]
            R[p] = b
            if b != -1:
                P[b] = p
            L[x] = p
        P[p] = x
        P[x] = g
        if g == -1:
            self.root = x
        elif L[g] == p:
            L[g] = x
        else:
            R[g] = x
        self.rot += 1

    def depth_stats(self):
        """(Summe der Tiefen, Höhe, Knotenzahl) aus der Form; Wurzel = Tiefe 0, leerer Baum (0, -1, 0)."""
        if self.root == -1:
            return 0, -1, 0
        L, R = self.L, self.R
        stack = [(self.root, 0)]
        total = height = count = 0
        while stack:
            x, d = stack.pop()
            count += 1
            total += d
            if d > height:
                height = d
            if L[x] != -1:
                stack.append((L[x], d + 1))
            if R[x] != -1:
                stack.append((R[x], d + 1))
        return total, height, count

    def depths_by_key(self):
        """Dict Schlüssel -> Tiefe (Wurzel 0)."""
        out = {}
        if self.root == -1:
            return out
        stack = [(self.root, 0)]
        while stack:
            x, d = stack.pop()
            out[self.key[x]] = d
            if self.L[x] != -1:
                stack.append((self.L[x], d + 1))
            if self.R[x] != -1:
                stack.append((self.R[x], d + 1))
        return out

    def inorder(self):
        out = []
        stack = []
        x = self.root
        while stack or x != -1:
            while x != -1:
                stack.append(x)
                x = self.L[x]
            x = stack.pop()
            out.append(self.key[x])
            x = self.R[x]
        return out

    def shape(self, x=None):
        """Schachtelform (Schlüssel, links, rechts) für kleine Bäume und Tests; None = leer."""
        if x is None:
            x = self.root
        if x == -1:
            return None
        return (self.key[x], self.shape(self.L[x]) if self.L[x] != -1 else None, self.shape(self.R[x]) if self.R[x] != -1 else None)

    def links_ok(self):
        """Elternzeiger passen zu den Kinderzeigern, die Wurzel hat keinen Vater, die Zahl der erreichbaren Knoten ist n."""
        if self.root == -1:
            return self.n == 0
        if self.P[self.root] != -1:
            return False
        stack = [self.root]
        count = 0
        while stack:
            x = stack.pop()
            count += 1
            for c in (self.L[x], self.R[x]):
                if c != -1:
                    if self.P[c] != x:
                        return False
                    stack.append(c)
        return count == self.n

    def order_ok(self):
        """Suchbaumordnung: die Inorder-Folge ist streng aufsteigend."""
        ks = self.inorder()
        return all(a < b for a, b in zip(ks, ks[1:]))

    def _replace_child(self, x, c):
        """Ersetzt im Vater von x den Teilbaum x durch c (c darf -1 sein)."""
        p = self.P[x]
        if c != -1:
            self.P[c] = p
        if p == -1:
            self.root = c
        elif self.L[p] == x:
            self.L[p] = c
        else:
            self.R[p] = c


class NaiveTree(Tree):
    """Einfügen ohne jeden Ausgleich; Löschen nach Hibbard mit Knuths Änderung (Nachfolger, Vorgänger oder Münzwurf; ein einziges Kind rückt nach)."""

    def insert(self, k):
        return self.attach(k)[1]

    def delete(self, k, mode, rng=None):
        """Hibbard-Löschen mit Knuths Änderung. mode „nachfolger“: ein Knoten mit zwei Kindern wird immer durch seinen Nachfolger ersetzt; „vorgaenger“: immer durch den Vorgänger;
        „muenzwurf“: Nachfolger oder Vorgänger je mit Wahrscheinlichkeit 1/2 (braucht rng). Rückgabe: Vergleiche der Suche."""
        x, c = self.find(k)
        if x == -1:
            raise KeyError(k)
        key, L, R = self.key, self.L, self.R
        if L[x] != -1 and R[x] != -1:
            if mode == "muenzwurf":
                nachfolger = rng.below(2) == 0
            elif mode in ("nachfolger", "vorgaenger"):
                nachfolger = mode == "nachfolger"
            else:
                raise ValueError(mode)
            if nachfolger:
                y = R[x]
                while L[y] != -1:
                    y = L[y]
                child = R[y]
            else:
                y = L[x]
                while R[y] != -1:
                    y = R[y]
                child = L[y]
            key[x] = key[y]
            self._replace_child(y, child)
            self.free.append(y)
        else:
            self._replace_child(x, L[x] if L[x] != -1 else R[x])
            self.free.append(x)
        self.n -= 1
        return c


class Treap(Tree):
    """Suchbaum nach Schlüsseln und Haldenordnung nach Prioritäten (kleiner = näher an der Wurzel); Priorität je Knoten zufällig (rng.random()) oder vorgegeben.
    Die Form hängt nur von Schlüsseln und Prioritäten ab: sie ist der Cartesian Tree der Prioritäten, gleich dem naiven Einfügen in Prioritätsreihenfolge."""

    def __init__(self, rng=None):
        super().__init__()
        self.pri: list = []
        self.rng = rng

    def _new(self, k, parent):
        i = super()._new(k, parent)
        while len(self.pri) <= i:
            self.pri.append(0.0)
        return i

    def insert(self, k, pri=None):
        z, c = self.attach(k)
        self.pri[z] = self.rng.random() if pri is None else pri
        pr, P = self.pri, self.P
        while P[z] != -1 and pr[z] < pr[P[z]]:
            self.rotate_up(z)
        return c

    def delete(self, k):
        """Löschen durch Rotieren nach unten (das Kind mit der kleineren Priorität steigt auf), dann das Blatt abhängen. Rückgabe: Vergleiche der Suche."""
        x, c = self.find(k)
        if x == -1:
            raise KeyError(k)
        L, R, pr = self.L, self.R, self.pri
        while L[x] != -1 or R[x] != -1:
            if L[x] == -1:
                ch = R[x]
            elif R[x] == -1:
                ch = L[x]
            else:
                ch = L[x] if pr[L[x]] < pr[R[x]] else R[x]
            self.rotate_up(ch)
        self._replace_child(x, -1)
        self.free.append(x)
        self.n -= 1
        return c

    def heap_ok(self):
        return all(self.P[x] == -1 or self.pri[self.P[x]] <= self.pri[x] for x in self.inorder_nodes())

    def inorder_nodes(self):
        out = []
        stack = []
        x = self.root
        while stack or x != -1:
            while x != -1:
                stack.append(x)
                x = self.L[x]
            x = stack.pop()
            out.append(x)
            x = self.R[x]
        return out


class AVLTree(Tree):
    """AVL-Baum: Höhenunterschied der Teilbäume höchstens 1; nach dem Einfügen höchstens ein Ausgleich (Einzel- oder Doppelrotation)."""

    def __init__(self):
        super().__init__()
        self.h: list = []

    def _new(self, k, parent):
        i = super()._new(k, parent)
        while len(self.h) <= i:
            self.h.append(1)
        self.h[i] = 1
        return i

    def _height(self, x):
        return self.h[x] if x != -1 else 0

    def _update(self, x):
        self.h[x] = 1 + max(self._height(self.L[x]), self._height(self.R[x]))

    def insert(self, k):
        z, c = self.attach(k)
        L, R, P, h = self.L, self.R, self.P, self.h
        y = P[z]
        while y != -1:
            old = h[y]
            self._update(y)
            bal = self._height(L[y]) - self._height(R[y])
            if bal > 1 or bal < -1:
                if bal > 1:
                    child = L[y]
                    if self._height(L[child]) >= self._height(R[child]):
                        self.rotate_up(child)
                        self._update(y)
                        self._update(child)
                    else:
                        g = R[child]
                        self.rotate_up(g)
                        self.rotate_up(g)
                        self._update(child)
                        self._update(y)
                        self._update(g)
                else:
                    child = R[y]
                    if self._height(R[child]) >= self._height(L[child]):
                        self.rotate_up(child)
                        self._update(y)
                        self._update(child)
                    else:
                        g = L[child]
                        self.rotate_up(g)
                        self.rotate_up(g)
                        self._update(child)
                        self._update(y)
                        self._update(g)
                break
            if h[y] == old:
                break
            y = P[y]
        return c

    def balance_ok(self):
        """Prüft aus der Form (nicht aus den gespeicherten Höhen): überall |Höhe links − Höhe rechts| ≤ 1."""
        return avl_ok_from_form(self)


class RBTree(Tree):
    """Rot-Schwarz-Baum nach dem Lehrbuch (Cormen, Leiserson, Rivest, Stein): rotes neues Blatt, Fixup in drei Fällen (Onkel rot: umfärben; sonst ein oder zwei Rotationen).
    Nur Einfügen. `fall1` zählt die Fälle „Onkel rot“, `recolor` die Knoten, deren Farbe wechselt."""

    def __init__(self):
        super().__init__()
        self.col: list = []
        self.recolor = 0
        self.fall1 = 0

    def _new(self, k, parent):
        i = super()._new(k, parent)
        while len(self.col) <= i:
            self.col.append(RED)
        self.col[i] = RED
        return i

    def insert(self, k):
        z, c = self.attach(k)
        L, R, P, col = self.L, self.R, self.P, self.col
        while P[z] != -1 and col[P[z]] == RED:
            p = P[z]
            g = P[p]
            u = R[g] if L[g] == p else L[g]
            if u != -1 and col[u] == RED:
                col[p] = BLACK
                col[u] = BLACK
                col[g] = RED
                self.recolor += 3
                self.fall1 += 1
                z = g
            else:
                if (L[g] == p) != (L[p] == z):
                    self.rotate_up(z)
                    p = z
                col[p] = BLACK
                col[g] = RED
                self.recolor += 2
                self.rotate_up(p)
                break
        if col[self.root] == RED:
            col[self.root] = BLACK
            self.recolor += 1
        return c

    def rb_ok(self):
        return rb_ok_from_form(self)


class SplayTree(Tree):
    """Splay-Baum (Sleator und Tarjan), von unten: Zig, Zig-Zig, Zig-Zag; jeder Zugriff und jedes Einfügen bringt den Knoten an die Wurzel."""

    def splay(self, x):
        P, L = self.P, self.L
        while P[x] != -1:
            p = P[x]
            g = P[p]
            if g == -1:
                self.rotate_up(x)
            elif (L[g] == p) == (L[p] == x):
                self.rotate_up(p)
                self.rotate_up(x)
            else:
                self.rotate_up(x)
                self.rotate_up(x)

    def insert(self, k):
        z, c = self.attach(k)
        self.splay(z)
        return c

    def access(self, k):
        """Erfolgreiche Suche mit anschließendem Splay; Rückgabe: Vergleiche (= Tiefe + 1 vor dem Splay). Die Rotationen dieses Zugriffs sind Vergleiche − 1."""
        x, c = self.find(k)
        if x == -1:
            raise KeyError(k)
        self.splay(x)
        return c


# --------------------------------------------------------------------------------------------- Prüfer aus der Form
def _heights_from_form(t: Tree):
    """Höhe (Knotenzahl auf dem längsten Weg nach unten) je Knoten, von unten nach oben aus den Kinderzeigern berechnet; (dict, Reihenfolge von oben nach unten)."""
    order = []
    stack = [t.root] if t.root != -1 else []
    while stack:
        x = stack.pop()
        order.append(x)
        for c in (t.L[x], t.R[x]):
            if c != -1:
                stack.append(c)
    hh = {}
    for x in reversed(order):
        a = hh[t.L[x]] if t.L[x] != -1 else 0
        b = hh[t.R[x]] if t.R[x] != -1 else 0
        hh[x] = 1 + max(a, b)
    return hh, order


def avl_ok_from_form(t: Tree) -> bool:
    hh, order = _heights_from_form(t)
    for x in order:
        a = hh[t.L[x]] if t.L[x] != -1 else 0
        b = hh[t.R[x]] if t.R[x] != -1 else 0
        if abs(a - b) > 1:
            return False
    return True


def rb_ok_from_form(t: RBTree) -> bool:
    """Wurzel schwarz, kein rotes Kind eines roten Knotens, auf jedem Weg zu einem leeren Platz gleich viele schwarze Knoten."""
    if t.root == -1:
        return True
    if t.col[t.root] != BLACK:
        return False
    order = []
    stack = [t.root]
    while stack:
        x = stack.pop()
        order.append(x)
        for c in (t.L[x], t.R[x]):
            if c != -1:
                stack.append(c)
    bh = {}
    for x in reversed(order):
        a = bh[t.L[x]] if t.L[x] != -1 else 1
        b = bh[t.R[x]] if t.R[x] != -1 else 1
        if a != b:
            return False
        if t.col[x] == RED:
            for c in (t.L[x], t.R[x]):
                if c != -1 and t.col[c] == RED:
                    return False
        bh[x] = a + (1 if t.col[x] == BLACK else 0)
    return True


# --------------------------------------------------------------------------------------------- Okasaki (funktional)
def _balance(c, l, k, r):
    """Okasaki: vier Fälle „rot-rot“ unter einem schwarzen Knoten werden zu einem roten Knoten mit zwei schwarzen Kindern. Rückgabe (Baum, Rotationen), Rotationen
    nach Fall: links-links und rechts-rechts je 1, links-rechts und rechts-links je 2."""
    if c == BLACK:
        if l is not None and l[0] == RED:
            if l[1] is not None and l[1][0] == RED:
                a, x, b, y, c2 = l[1][1], l[1][2], l[1][3], l[2], l[3]
                return (RED, (BLACK, a, x, b), y, (BLACK, c2, k, r)), 1
            if l[3] is not None and l[3][0] == RED:
                a, x, b, y, c2 = l[1], l[2], l[3][1], l[3][2], l[3][3]
                return (RED, (BLACK, a, x, b), y, (BLACK, c2, k, r)), 2
        if r is not None and r[0] == RED:
            if r[1] is not None and r[1][0] == RED:
                b, y, c2, z, d = r[1][1], r[1][2], r[1][3], r[2], r[3]
                return (RED, (BLACK, l, k, b), y, (BLACK, c2, z, d)), 2
            if r[3] is not None and r[3][0] == RED:
                b, y, c2, z, d = r[1], r[2], r[3][1], r[3][2], r[3][3]
                return (RED, (BLACK, l, k, b), y, (BLACK, c2, z, d)), 1
    return (c, l, k, r), 0


def okasaki_insert(t, x):
    """Einfügen nach Okasaki (1999): Rückgabe (neuer Baum, Vergleiche, Rotationen). Tupel (Farbe, links, Schlüssel, rechts); doppelte Schlüssel werden abgelehnt."""
    counter = [0, 0]

    def ins(s):
        if s is None:
            return (RED, None, x, None)
        counter[0] += 1
        c, l, k, r = s
        if x < k:
            sub, rots = _balance(c, ins(l), k, r)
        elif x > k:
            sub, rots = _balance(c, l, k, ins(r))
        else:
            raise ValueError(f"Schlüssel {x!r} ist schon vorhanden")
        counter[1] += rots
        return sub

    s = ins(t)
    return (BLACK, s[1], s[2], s[3]), counter[0], counter[1]


def okasaki_build(folge):
    """Rückgabe (Baum, Vergleiche, Rotationen) für eine ganze Einfügefolge."""
    t = None
    comps = rots = 0
    for k in folge:
        t, c, r = okasaki_insert(t, k)
        comps += c
        rots += r
    return t, comps, rots


def tuple_depth_stats(t):
    """(Summe der Tiefen, Höhe, Knotenzahl) eines Tupelbaums (Farbe, links, Schlüssel, rechts); Wurzel = 0."""
    if t is None:
        return 0, -1, 0
    stack = [(t, 0)]
    total = height = count = 0
    while stack:
        s, d = stack.pop()
        count += 1
        total += d
        height = max(height, d)
        if s[1] is not None:
            stack.append((s[1], d + 1))
        if s[3] is not None:
            stack.append((s[3], d + 1))
    return total, height, count


def tuple_rb_ok(t) -> bool:
    """Regeln aus der Form: Wurzel schwarz, kein Rot-Rot, gleiche schwarze Höhe; ungeordnete Schlüssel prüft der Aufrufer."""
    def bh(s):
        if s is None:
            return 1
        a, b = bh(s[1]), bh(s[3])
        if a < 0 or b < 0 or a != b:
            return -1
        if s[0] == RED and ((s[1] is not None and s[1][0] == RED) or (s[3] is not None and s[3][0] == RED)):
            return -1
        return a + (1 if s[0] == BLACK else 0)

    return t is None or (t[0] == BLACK and bh(t) > 0)


def tuple_inorder(t):
    return [] if t is None else tuple_inorder(t[1]) + [t[2]] + tuple_inorder(t[3])


# --------------------------------------------------------------------------------------------- Aufbau und Zeichnung
@dataclass
class Built:
    """Ergebnis von `build`: Zähler und Kennzahlen aus der Endform; `tree` ist ein Tree oder (Okasaki) ein Tupelbaum."""
    struktur: str
    n: int
    comps: int                 # Vergleiche beim Einfügen, Summe über alle Einfügungen
    rot: int                   # Rotationen, Summe über alle Einfügungen (Okasaki: nach Muster gezählt, links-links und rechts-rechts je 1, links-rechts und rechts-links je 2)
    recolor: int | None        # Umfärbungen (Lehrbuch-Rot-Schwarz), sonst None
    depth_sum: int
    height: int
    tree: object
    rb_verfahren: str | None = None


def build(struktur: str, folge, rng=None, rb_verfahren: str = "Lehrbuch") -> Built:
    """Baut den Baum der Struktur aus der Einfügefolge. `rng` (SplitMix64) liefert die Treap-Prioritäten (getrennt vom Zufall der Folge)."""
    n = len(folge)
    if struktur == "rb" and rb_verfahren == "Okasaki":
        t, comps, rots = okasaki_build(folge)
        s, h, cnt = tuple_depth_stats(t)
        return Built("rb", n, comps, rots, None, s, h, t, "Okasaki")
    tree = {"naiv": NaiveTree, "avl": AVLTree, "rb": RBTree, "splay": SplayTree}.get(struktur)
    if struktur == "treap":
        tree = Treap(rng)
    elif tree is None:
        raise ValueError(struktur)
    else:
        tree = tree()
    comps = 0
    for k in folge:
        comps += tree.insert(k)
    s, h, cnt = tree.depth_stats()
    recolor = tree.recolor if struktur == "rb" else None
    return Built(struktur, n, comps, tree.rot, recolor, s, h, tree, "Lehrbuch" if struktur == "rb" else None)


def nodes_for_drawing(built: Built):
    """Knoten zum Zeichnen: Liste (Schlüssel, Tiefe, Schlüssel des Vaters oder None, Farbe oder None); Farbe nur bei Rot-Schwarz (RED/BLACK)."""
    out = []
    t = built.tree
    if isinstance(t, Tree):
        if t.root == -1:
            return out
        stack = [(t.root, 0, None)]
        while stack:
            x, d, par = stack.pop()
            col = t.col[x] if isinstance(t, RBTree) else None
            out.append((t.key[x], d, par, col))
            if t.L[x] != -1:
                stack.append((t.L[x], d + 1, t.key[x]))
            if t.R[x] != -1:
                stack.append((t.R[x], d + 1, t.key[x]))
        return out
    if t is None:
        return out
    stack = [(t, 0, None)]
    while stack:
        s, d, par = stack.pop()
        out.append((s[2], d, par, s[0]))
        if s[1] is not None:
            stack.append((s[1], d + 1, s[2]))
        if s[3] is not None:
            stack.append((s[3], d + 1, s[2]))
    return out
