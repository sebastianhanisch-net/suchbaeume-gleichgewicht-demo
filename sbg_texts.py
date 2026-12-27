"""Texte der App (Markdown), an einer Stelle, damit Tests und README sie lesen können. Zahlen, die hier stehen, stehen auch in der README und sind in tests/test_claims.py nachgerechnet;
Zahlen der Experimente werden zur Laufzeit aus den Tabellen und Verdikt-Funktionen eingesetzt. Alle Daten der Demo sind erfunden (Kundennummern, Artikelnummern); keine Beratung."""

TITLE = "🌲 Suchbäume im Gleichgewicht: Zufall, Drehregeln, Zugriffsmuster"

INTRO_MARKDOWN = """
**Ein Suchbaum, in den man Schlüssel einfach einfügt, hängt an der Reihenfolge.** Bei zufälliger Folge ist er im Mittel nur etwas über ein Drittel tiefer als der beste mögliche
Baum (das 1,35- bis 1,38-Fache der mittleren Tiefe bei n = 100 bis 131 072, Wurzel = Tiefe 0), seine **Höhe** aber ein Vielfaches der optimalen; bei sortierter Folge wird er ein **Pfad**.
**Treap** (zufällige Prioritäten), **AVL-Baum** (Höhenregel) und **Rot-Schwarz-Baum** (Färbungsregel) verhindern das mit **Rotationen**; der **Splay-Baum** dreht jeden Zugriff an die Wurzel und
zahlt je Zugriff nur, was er anfasst. Die Demo zählt getrennt in **Vergleichen**, **Rotationen** und Umfärbungen: eine Struktur kann in der einen Einheit gewinnen und in der anderen verlieren.

*Anwendungsbeispiel:* Kundennummern und Artikelnummern (erfunden), die in der Reihenfolge ihrer Anlage, also aufsteigend, eingehen. Alle Daten sind erfunden; die Demo gibt keine Beratung.
Weiter unten: fünf Experimente (**🔬**), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**. Verwandte Stücke der Reihe, nur beim Namen: `huffman-demo`
(optimale Suchbäume und Entropie: die Entropie als Untergrenze behandelt dieses Stück, hier nicht), `kd-baum-demo` (Suchbaum mit Teilungsregel), `lca-anfragen-demo` (Cartesian Tree und Bereichsminimum).
"""

HOW_MARKDOWN = """
1. **Suchbaum:** links kleinere, rechts größere Schlüssel. **Einfügen** hängt den neuen Schlüssel als Blatt an; ohne weitere Regel entscheidet allein die Reihenfolge der Schlüssel über die Form.
   Gezählt wird in **Vergleichen** (Knoten auf dem Abstiegsweg; bei einer erfolgreichen Suche zählt der Treffer mit, also Tiefe + 1), in **Rotationen** (eine Doppelrotation sind zwei) und in **Umfärbungen** (Knoten, deren Farbe wechselt).
2. **Treap:** jeder Schlüssel bekommt eine zufällige Priorität; nach dem Einfügen wird rotiert, bis die Prioritäten von oben nach unten kleiner werden (Haldenordnung). Die Form hängt nur von Schlüsseln und Prioritäten ab (Cartesian Tree), nie von der Reihenfolge.
3. **AVL-Baum:** an jedem Knoten unterscheiden sich die Höhen der beiden Teilbäume um höchstens 1; nach dem Einfügen genügt eine Einzel- oder Doppelrotation.
4. **Rot-Schwarz-Baum:** Knoten sind rot oder schwarz (Wurzel schwarz, kein roter Knoten mit rotem Kind, gleich viele schwarze Knoten auf jedem Weg). Für **dieselbe Folge** gibt es zwei Lehrbuchverfahren mit verschiedenen Formen: das **Lehrbuch** (Cormen, Leiserson, Rivest, Stein: rotes Blatt, Umfärben bei rotem Onkel, sonst ein oder zwei Rotationen) und **Okasaki** (funktional: vier Muster werden zu einem roten Knoten mit zwei schwarzen Kindern). Die Demo nennt immer das Verfahren.
   Bei Okasaki zählt die Demo die Rotationen nach Muster (links-links und rechts-rechts je eine, links-rechts und rechts-links je zwei) und keine Umfärbungen.
5. **Splay-Baum** (Sleator und Tarjan, von unten): jeder Zugriff und jedes Einfügen dreht den Knoten durch Zig, Zig-Zig und Zig-Zag an die Wurzel. Ein Zugriff kostet (Tiefe + 1) Vergleiche **und** Tiefe Rotationen: beide Einheiten stehen immer da.
6. **Statisch optimaler Suchbaum** (Knuth-DP, nur erfolgreiche Suchen): der beste Baum für **bekannte** Zugriffshäufigkeiten; er dient hier nur als Wahrheit und Maßstab (er kennt die Häufigkeiten, die anderen Strukturen nicht).
7. **Zufallsbaum** heißt hier: Suchbaum aus gleichverteilt zufälliger Einfügereihenfolge. Das Wort steht in der Reihe für vier verschiedene Verteilungen (siehe unten).
"""

ZUFALLSBAUM_MARKDOWN = """
| Verteilung („Zufallsbaum“) | Erzeugung | Höhe wächst wie |
|---|---|---|
| gleichverteilter beschrifteter Baum | gleiche Wahrscheinlichkeit für jeden der n^(n−2) Bäume (Prüfer-Code) | √n (Nachbardemo, hier nicht gemessen) |
| zufälliger rekursiver Baum | jeder neue Knoten hängt an einem gleichverteilt gewählten früheren | e·ln n (Pittel 1994; Kurzfassung gelesen, hier nicht gemessen) |
| bedingter Galton–Watson-Baum | Verzweigungsprozess, bedingt auf n Knoten | von der Nachkommenverteilung abhängig (Nachbardemo) |
| **Suchbaum aus zufälliger Einfügefolge (diese Demo)** | n! gleich wahrscheinliche Reihenfolgen, Schlüssel eingefügt wie oben | α·ln n − β·ln ln n + O(1) mit α = 4,311 und β = 1,953 (Devroye 1987; Reed, zitiert nach Morin); **hier exakt gerechnet** |
"""

ASSUMPTIONS_MARKDOWN = """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Nur Einfügen und erfolgreiche Suchen** | Erfolglose Suchen und das Löschen in AVL- und Rot-Schwarz-Bäumen sind **nicht gemessen**. Beim naiven Baum und beim Treap ist das Löschen gemessen (Experiment 5), und dort hängt der Befund an der Löschregel. | B-Bäume (Seiten statt Knoten) sind hier nur ein Absatz, nicht gemessen |
| **Paarweise verschiedene Schlüssel** | Doppelte Schlüssel werden abgelehnt (Fehler), nicht gezählt. | andere Behandlung von Duplikaten (Zähler im Knoten) |
| **Die Höhenkonstante 4,311 ln n** | Aus der Literatur, nur Suchtreffer gelesen. Die exakte Rechnung zeigt, dass die Höhe bei n = 100 000 erst 0,80 der Konstante mal ln n erreicht (Rest: −1,953 ln ln n und O(1)-Glieder). | – |
| **Rot-Schwarz = ein Verfahren** | Es gibt zwei Lehrbuchverfahren mit verschiedenen Formen derselben Folge (Experiment 1). „Rot-Schwarz schlechter als AVL“ stimmt nicht allgemein: bei zufälliger Folge liegen beide nahe beieinander. | – |
| **Splay „statisch optimal“** | Ist ein O(·)-Satz. Gemessen liegt Splay bei Zipf-Zugriffen über dem Optimum (Faktor in Experiment 4); er zählt außerdem Rotationen bei jedem Zugriff. | – |
| **Zeit und Cache** | Gezählt werden Vergleiche, Rotationen und Umfärbungen, **keine Sekunden**. Zeigerverfolgung im Cache, B-Bäume und Festplattenseiten sind nicht gemessen. | – |
| **Ein Zugriffsmuster je Zelle** | Experiment 4 misst n = 1 023 und eine Zuordnung Rang → Schlüssel je Exponent (Band über 20 Zuordnungen beim Optimum); zeitliche Nähe mit je einer Folge. Eine Zelle ist keine Regel. | – |
| **Zufallsbaum nicht gleich Zufallsbaum** | Das Wort meint in der Reihe vier Verteilungen (Tabelle oben); die Höhen sind verschieden. | A1, A3 der Reihe |
"""

FORMULAS_LESEHILFE = """
**Lesehilfe.** *Gegeben:* eine Folge paarweise verschiedener Schlüssel, die in dieser Reihenfolge in einen Suchbaum eingefügt werden, oder eine Folge von Zugriffen. *Gesucht:* die Tiefe und Höhe des entstehenden Baums,
die Kosten je Einfügen und je Zugriff (in Vergleichen und Rotationen) und der Vergleich mit dem besten möglichen Baum. Die Formeln unten sind **kein vollständiges Optimierungsmodell**, sondern die Rechenregeln, auf denen die
Experimente beruhen (Skizze); die Verfahren selbst (Rotationen, Fixup) stehen im Code und sind dort gegen unabhängige Fassungen geprüft.

| Symbol | Bedeutung |
|---|---|
| n | Zahl der Schlüssel |
| Tiefe d | Zahl der Kanten von der Wurzel (Wurzel = 0) |
| Höhe H | größte Tiefe (Kanten); der leere Baum hat H = −1 |
| H_n | harmonische Zahl 1 + 1/2 + … + 1/n (im Satz zur Höhe heißt H_m die Höhe eines Zufallsbaums mit m Schlüsseln) |
| I_n | Summe der Tiefen eines Zufallsbaums mit n Schlüsseln |
| w_i | Zugriffswahrscheinlichkeit des i-ten Schlüssels (Summe 1) |
| s_x | Zahl der Knoten im Teilbaum von x (Splay) |
"""

FORMULAS_MARKDOWN = r"""
**Zufallsbaum (gleichverteilt zufällige Einfügefolge).** Die Wurzel ist jeder der n Schlüssel mit Wahrscheinlichkeit 1/n, und die beiden Teilbäume sind unabhängige Zufallsbäume. Für die Tiefensumme folgt

$$I_n = n - 1 + \frac{2}{n}\sum_{k=0}^{n-1} I_k, \qquad I_n = 2(n+1)H_n - 4n,$$

also die mittlere Tiefe $I_n / n = 2\left(1 + \tfrac{1}{n}\right)H_n - 4 \approx 2\ln n$ (Wurzel = 0). Ein vollständiger Baum hat die Tiefensumme $\sum_{k=1}^{n}\lfloor\log_2 k\rfloor$; das Verhältnis der mittleren Tiefen strebt gegen $2\ln 2 \approx 1{,}386$.

**Höhenverteilung (Rekursion, exakt gerechnet).** Mit $P(H_0 \le -1) = 1$ und der Wurzel an der Stelle $k$ gilt für $m \ge 1$

$$P(H_m \le h) = \frac{1}{m}\sum_{k=1}^{m} P(H_{k-1} \le h-1)\, P(H_{m-k} \le h-1), \qquad E[H_m] = \sum_{h \ge 0} P(H_m > h).$$

Die Summe ist je Stufe $h$ eine Faltung; die Demo rechnet sie mit der schnellen Fourier-Transformation (Gegenprobe: Aufzählung aller Reihenfolgen bis n = 8 und Brüche bis n = 12).

**Quicksort.** Mit dem ersten Element als Pivot vergleicht Quicksort jedes Element mit den Pivots seiner Vorfahren im Suchbaum der Folge: die Zahl der Vergleiche ist die Tiefensumme, im Mittel $2(n+1)H_n - 4n$.

**Treap.** Die Form ist der Cartesian Tree der Prioritäten $p$ in Schlüsselordnung: Wurzel des Intervalls $[i, j]$ ist $\arg\min_{k \in [i,j]} p_k$; sie hängt nicht von der Einfügereihenfolge ab.

**AVL-Baum.** Mindestknotenzahl bei Höhe $h$ (Kanten):

$$N(0) = 1,\quad N(1) = 2,\quad N(h) = N(h-1) + N(h-2) + 1,$$

die größte Höhe bei $n$ Knoten ist das größte $h$ mit $N(h) \le n$. Bei aufsteigender Einfügefolge zählt die Demo $n - \lfloor\log_2 n\rfloor - 1$ Rotationen (für n bis 512 gemessen, nicht bewiesen).

**Rot-Schwarz-Baum.** Aus der Literatur (Demaine und Leiserson, MIT 6.046J, Vorlesung 10; hier nur an Instanzen geprüft): die Höhe in Kanten der Knoten ist höchstens $2\log_2(n+1) - 1$.

**Splay-Baum.** Mit dem Potential $\Phi = \sum_x \log_2 s_x$ gilt für einen Zugriff auf $x$ (Sleator und Tarjan 1985; die Demo prüft es an Zugriffen)

$$\text{Rotationen} + \Delta\Phi \le 3\left(\log_2 n - \log_2 s_x\right) + 1.$$

Die Rotationen eines Zugriffs sind genau (Vergleiche − 1).

**Statisch optimaler Suchbaum (Knuth 1971).** Für Gewichte $w_i$ ist $e(i,j)$ die kleinste erwartete Zahl besuchter Knoten im Intervall $i..j$:

$$e(i,j) = \sum_{l=i}^{j} w_l + \min_{i \le r \le j}\bigl(e(i,r-1) + e(r+1,j)\bigr), \qquad e(i,i-1) = 0.$$

Die Wurzelmonotonie $r(i,j-1) \le r(i,j) \le r(i+1,j)$ macht das DP quadratisch; die Demo nutzt es nur als Wahrheit und Maßstab.

**Literatur.** An den einschlägigen Stellen gelesen: Sleator und Tarjan, *Self-adjusting binary search trees*, JACM 1985; Seidel und Aragon, *Randomized search trees*, Algorithmica 1996; Okasaki, *Red-black trees in a functional setting*,
J. Functional Programming 1999; Devroye, Acta Informatica 1987 (Höhe zufälliger Suchbäume); Morin, *Open Data Structures* (dort auch Reed zur Höhe); Demaine und Leiserson, MIT 6.046J, Vorlesung 10; Culberson und Evans 1994 (Löschen).
Nicht gelesen: Knuth, *Optimum binary search trees*, Acta Informatica 1971; Cormen, Leiserson, Rivest und Stein, *Introduction to Algorithms*; Eppinger 1983 und Culberson 1985. Die Konstanten und Schranken werden hier nur an Instanzen geprüft, nicht bewiesen.
"""

EXP1_CAPTION = (
    "Einheiten: **Vergleiche** je Einfügen (Knoten auf dem Abstiegsweg), **Rotationen** je Einfügen, Umfärbungen je Einfügen (nur Rot-Schwarz, Lehrbuch); Tiefe mit Wurzel 0, Höhe in Kanten. "
    "Zufällige Reihenfolgen: Mittel über 8 Folgen (± Standardfehler der Höhe), sonst eine Folge. Schlüssel sind Ränge 1 bis n."
)
EXP2_CAPTION = (
    "Aufsteigende Folge mit s zufälligen Vertauschungen (oder in Blöcken, innen gemischt), n = 2 000, naiver Baum; **100 Folgen je Zelle**, Mittel ± Standardfehler. Eingefroren (die naiven Folgen kosten bis zu 2 Mio. Vergleiche). "
    "Der Treap-Wert ist das Mittel über 8 echte Einfügefolgen: seine Form hängt nicht von der Reihenfolge ab, die Werte streuen nur um den Zufallsbaum."
)
EXP3_CAPTION = (
    "Zufallsbaum = gleichverteilt zufällige Einfügereihenfolge. **Exakt** gerechnet (Rekursion über die Höhenverteilung, FFT), bis n = 131 072 vorgerechnet und eingefroren. "
    "Gegenprobe live bis n = 3 000: 100 zufällige Folgen (Monte Carlo, Standardfehler) und die exakte Verteilung als Histogramm."
)
EXP4_CAPTION = (
    "n = 1 023 Schlüssel. **Erwartete Vergleiche je Zugriff** (Tiefe + 1) und, getrennt, **Rotationen je Zugriff** (Splay dreht Vergleiche − 1; AVL und der statisch optimale Baum drehen beim Zugriff nichts). "
    "Das Optimum (Knuth) kennt die Häufigkeiten, die anderen nicht. Eingefroren; Zipf: eine Zuordnung Rang → Schlüssel je Exponent, das Band des Optimums über 20 Zuordnungen steht in der Tabelle."
)
EXP5_CAPTION = (
    "Je Runde ein zufälliger vorhandener Schlüssel gelöscht, ein neuer zufälliger eingefügt (n bleibt). Mittlere Tiefe (Wurzel 0) nach r Runden, Mittel ± Standardfehler über die Folgen; gestrichelt der exakte Zufallsbaum. "
    "Eingefroren; die Live-Probe unten rechnet n = 64 mit 4 Folgen."
)
