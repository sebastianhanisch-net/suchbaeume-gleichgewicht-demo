# Suchbäume im Gleichgewicht: Zufall, Drehregeln, Zugriffsmuster – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-suchbaeume-gleichgewicht-demo.streamlit.app/)** (Adresse `sebastianhanisch-suchbaeume-gleichgewicht-demo`). Quellcode: [github.com/sebastianhanisch-net/suchbaeume-gleichgewicht-demo](https://github.com/sebastianhanisch-net/suchbaeume-gleichgewicht-demo).

Stück der Bäume-Linie „Struktur und Suche“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Vehikel ist der **binäre Suchbaum** und die Frage, was ihn flach hält: der Zufall der Einfügereihenfolge, eine Drehregel (Treap, AVL, Rot-Schwarz) oder das Zugriffsmuster (Splay). Fünf Experimente messen das an erfundenen Daten (Kunden- und Artikelnummern). Andere Demos der Reihe werden nur beim Namen genannt: `huffman-demo` (optimale Suchbäume und die Entropie als Untergrenze; die Entropie behandelt dieses Stück nicht), `kd-baum-demo` und `lca-anfragen-demo`.

## Warum dieses Problem

Kundennummern werden in der Reihenfolge ihrer Anlage vergeben, also aufsteigend. Wer sie ohne weitere Regel in einen Suchbaum einfügt, bekommt einen Pfad. Wer sie zufällig mischt, bekommt im Mittel einen brauchbaren Baum, aber mit einer Höhe, die ein Vielfaches der optimalen ist. Die Demo trennt, **was** die Gleichgewichtsregeln leisten (die Höhe begrenzen, die mittlere Tiefe senken), **was** sie kosten (Rotationen, Umfärbungen) und **wo** ein Baum ohne Regel bei der mittleren Tiefe nicht schlechter ist als der Zufallsbaum (zufällige Folge; gegen AVL und Rot-Schwarz liegt er dort rund ein Drittel höher, bei n = 2000).

## Modell

* **Suchbaum:** paarweise verschiedene Schlüssel, links kleiner, rechts größer, Einfügen als Blatt. Nur Einfügen, erfolgreiche Suchen und (Experiment 5) Löschen im naiven Baum und im Treap; erfolglose Suchen und das Löschen in AVL- und Rot-Schwarz-Bäumen sind nicht gemessen.
* **Zähleinheiten, nie vermischt:** **Vergleiche** = besuchte Knoten auf dem Abstiegsweg (Einfügen: Tiefe des neuen Knotens; erfolgreiche Suche: Tiefe + 1, der Treffer zählt), **Rotationen** (eine Doppelrotation sind zwei; ein Splay-Zugriff braucht Vergleiche − 1 Rotationen), **Umfärbungen** (Knoten, deren Farbe wechselt). **Tiefe:** Wurzel = 0, Höhe = größte Tiefe in Kanten. Der Nullpunkt der Tiefe steht bei jeder Verhältniszahl dabei: die mittlere Tiefe eines Zufallsbaums ist das 1,35- bis 1,38-Fache der optimalen, wenn die Wurzel Tiefe 0 hat, und das 1,29- bis 1,36-Fache, wenn Vergleiche (Tiefe + 1) gezählt werden; beide streben gegen 2 ln 2 = 1,386.
* **Zählweise der Bäume:** ein Suchbaum der Einfügefolge; **Zufallsbaum** heißt hier: gleichverteilt zufällige Einfügereihenfolge (n! gleich wahrscheinliche Reihenfolgen, nicht Catalan-gleichverteilte Formen). Das Wort steht in der Reihe für vier verschiedene Verteilungen (gleichverteilter beschrifteter Baum, rekursiver Baum, bedingter Galton–Watson-Baum, Suchbaum aus Zufallsfolge); die Tabelle dazu steht in der App.
* **Rot-Schwarz:** zwei Lehrbuchverfahren mit verschiedenen Formen für dieselbe Folge: Lehrbuch (Cormen, Leiserson, Rivest, Stein, Fixup in drei Fällen) und Okasaki (funktional). Die Demo nennt immer das Verfahren; Okasaki zählt Rotationen nach Muster (links-links und rechts-rechts je 1, links-rechts und rechts-links je 2) und keine Umfärbungen.
* **Statisch optimaler Baum (Knuth-DP):** nur als Wahrheit und Maßstab, nur erfolgreiche Suchen, Kosten in Vergleichen.
* Formeln stehen im 📐-Expander der App, je Display-Gleichung ein `$$`-Block. Die Konstanten und Schranken der Literatur (Höhe 4,311 ln n, Rot-Schwarz 2 log₂(n+1) − 1, Zugriffslemma des Splay-Baums) werden nur an Instanzen geprüft, nicht bewiesen.

## Methodik

* **Experiment 1 (Reihenfolge entscheidet):** sechs Einfügereihenfolgen × sechs Strukturen (naiv, Treap, AVL, Rot-Schwarz Lehrbuch, Rot-Schwarz Okasaki, Splay); live bis n = 1000 (zufällige Reihenfolgen: Mittel über 8 Folgen), eingefroren n = 2000 (zufällig: 20 Folgen) und n = 20000 (zufällig: 4 Folgen).
* **Experiment 2 (wie viel Zufall):** n = 2000, aufsteigende Folge mit s zufälligen Vertauschungen oder in Blöcken, innen gemischt; naiver Baum, **100 Folgen je Zelle**, Mittel ± Standardfehler; Treap als Kontrolle (8 Folgen).
* **Experiment 3 (mittlere Tiefe gut, Höhe schlecht):** die Höhenverteilung des Zufallsbaums **exakt** aus der Rekursion P(H_m ≤ h) = (1/m) Σ P(H_{k−1} ≤ h−1) P(H_{m−k} ≤ h−1) (schnelle Fourier-Transformation), für alle n bis 131072 in einem Lauf; Gegenprobe live bis n = 3000 mit 100 zufälligen Folgen (zweites Verfahren: Cartesian Tree der Einfügezeitpunkte) und dem Quicksort-Vergleich.
* **Experiment 4 (Zugriffsmuster):** n = 1023; Zipf mit Exponent 0; 0,5; 1; 1,5; 2 (ganzzahlige Potenzen und Quadratwurzel, kein C-Potenzieren), aufsteigende Rundläufe, zeitliche Nähe (Wahrscheinlichkeit q, Fenster w). Splay: Warmlauf 30 n Zugriffe, Messung 60000 Zugriffe in 10 Blöcken; **immer in beiden Einheiten** (Vergleiche, Rotationen). AVL: Baum aus zufälliger Einfügefolge, Mittel über 10 Folgen, keine Rotation beim Zugriff. Das Optimum kennt die Häufigkeiten, nicht die Reihenfolge der Zugriffe.
* **Experiment 5 (Löschen):** je Runde ein zufälliger vorhandener Schlüssel gelöscht und ein neuer eingefügt (n bleibt); Regeln: immer Nachfolger (Hibbards Löschen mit Knuths Änderung: hat der Knoten nur ein Kind, rückt es nach; nach Culberson und Evans 1994), Münzwurf Nachfolger/Vorgänger, Treap (Rotieren nach unten); n = 64 (40 Folgen), 128 (24), 256 (16), 512 (8); Referenz ist der exakte Zufallsbaum 2 (1 + 1/n) H_n − 4.
* **Zufall:** SplitMix64 mit eigenem Zufalls-Seed je Zweck (Reihenfolgen, Treap-Prioritäten, Zuordnung Rang → Schlüssel, Zugriffsfolgen, Löschläufe); die eingefrorenen Tabellen hängen an festen Werten, nicht am Regler. Summen laufen von links nach rechts: die Zahlen sind auf Windows und Linux bitgleich.

## Befunde (gemessen, keine Behauptungen)

Alle Werte mit den festen Zufalls-Seeds der Tabellen (`data/sbg_tables.json`, Erzeuger `tools/sbg_make_tables.py`). Jede Zahl ist in `tests/test_claims.py` nachgerechnet. Die Einheit steht in jeder Zeile.

| Frage | Befund |
|---|---|
| Aufsteigende Folge, n = 2000: naiver Baum | Höhe 1999 (Pfad), mittlere Tiefe 999,5, 999,5 Vergleiche je Einfügen |
| Aufsteigende Folge, n = 2000: Höhe je Struktur (Kanten; optimal 10) | AVL 10, Okasaki 15, Rot-Schwarz Lehrbuch 18, Treap 24, Splay 1999 |
| Aufsteigende Folge, n = 20000: Höhe (optimal 14) | AVL 14, Okasaki 18, Rot-Schwarz Lehrbuch 25 |
| AVL, aufsteigend, n = 2000: Rotationen je Einfügen | 0,995 (genau n − Stellenzahl(n) = 1989 Rotationen) |
| Rot-Schwarz Lehrbuch, aufsteigend, n = 2000 | 0,991 Rotationen und 4,950 Umfärbungen je Einfügen, 16,46 Vergleiche je Einfügen (AVL: 9,98) |
| Splay-Baum, aufsteigend, n = 2000 | 1,000 Vergleich und 1,000 Rotation je Einfügen, Höhe 1999: der Aufbau ist billig, die Form ein Pfad |
| Zufällige Folge, n = 2000, Mittel über 20 Folgen (Höhe) | naiv 24,1, Treap 23,4, Splay 24,6, AVL 12,1, Rot-Schwarz Lehrbuch 12,7, Okasaki 13,8 (optimal 10) |
| Zufällige Folge, n = 2000 (mittlere Tiefe, Wurzel 0) | naiv 12,25; exakter Zufallsbaum 12,36; AVL 9,22; optimal 8,98 |
| Zufällige Folge, n = 20000, Mittel über 4 Folgen (Höhe; optimal 14) | naiv 32,0, AVL 16,0, Rot-Schwarz Lehrbuch 16,5, Okasaki 19,0 |
| Fast sortiert, n = 2000: aufsteigend mit s Vertauschungen (100 Folgen; mittlere Tiefe, Wurzel 0) | s = 5: 512,8 ± 14,1 (Einzelfolgen 206,9 bis 868,2); s = 20: 210,3; s = 100: 60,2; s = 400: 23,9; s = 2000 (= n): 12,98; s = 8000: 12,41 |
| Abstand zum exakten Zufallsbaum (12,36), Basis: Zufallsbaum | s = 2000: +5,0 %; s = 8000 (= 4 n): +0,4 % |
| Aufsteigende Blöcke, innen gemischt, n = 2000 (100 Folgen) | Blockgröße 2: 748,7; 32: 129,2; 512: 19,5; 2000: 12,31 |
| Treap, dieselben Folgen (8 je Zelle) | mittlere Tiefe 11,9 bis 12,7 in allen 14 Zellen: er bleibt ein Zufallsbaum |
| Zufallsbaum, n = 100 / 1000 / 10000 / 100000: erwartete Höhe (exakt) | 12,29 / 21,04 / 30,22 / 39,60 (Streuung 1,59 / 1,91 / 2,08 / 2,18) |
| Dieselben n: optimale Höhe; größter AVL-Baum | 6 / 9 / 13 / 16; 8 / 13 / 17 / 22 |
| Zufallsbaum: mittlere Tiefe ÷ optimale (Wurzel 0) | 1,35 / 1,38 / 1,37 / 1,37 (n = 131072: 1,38); mit Vergleichen (Tiefe + 1): 1,29 (n = 100) bis 1,36 (n = 131072) |
| Höhe ÷ (4,311 ln n) bei n = 1000 und n = 100000 | 0,71 und 0,80 (4,311 nach Devroye 1987) |
| Quicksort (erstes Element als Pivot) | Vergleiche = Summe der Tiefen des Suchbaums derselben Folge, an 40 Folgen geprüft; Erwartung 2 (n + 1) H_n − 4 n |
| Zipf s = 1, n = 1023 (Vergleiche je Zugriff) | Optimum 5,95 (Band über 20 Zuordnungen 5,58 bis 6,08), AVL 9,14, Splay 8,76 und dazu 7,76 Rotationen (zusammen 16,52) |
| Gleichverteilt (s = 0), n = 1023 | Optimum 9,01, AVL 9,26, Splay 12,46 und 11,46 Rotationen |
| Zipf s = 2, n = 1023 | Optimum 1,95, AVL 9,27, Splay 2,54 und 1,54 Rotationen (zusammen 4,08) |
| Aufsteigende Rundläufe, n = 1023 | erste Runde Splay 3,49 Vergleiche, danach 5,37 und 4,37 Rotationen (zusammen 9,74) gegen AVL 9,26 |
| Zeitliche Nähe q = 0,9, w = 8, n = 1023 | Splay 4,13 und 3,13 Rotationen (zusammen 7,26) gegen AVL 9,26 und Optimum 8,78 |
| Zählung über die 10 Zugriffsmuster | Splay unter AVL in 7 (nur Vergleiche), in 4 (Vergleiche + Rotationen) |
| Löschen, immer Nachfolger, nach 16 n² Runden (n = 64, 128) bzw. 8 n² (256) bzw. 4 n² (512): mittlere Tiefe ± Standardfehler | 5,35 ± 0,05 (exakt 5,64); 6,69 ± 0,08 (6,95); 8,68 ± 0,14 (8,30); 11,35 ± 0,31 (9,66) |
| Dasselbe als Abstand zum exakten Zufallsbaum, Basis: Zufallsbaum | −5,0 %; −3,7 %; +4,6 %; +17,5 % |
| Löschen, Münzwurf, derselbe Zeitpunkt | 5,01; 6,14; 7,23; 8,33: in allen vier Größen 11 bis 14 % unter dem Zufallsbaum |
| Löschen, Treap (Kontrolle) | 5,67; 6,78; 8,15; 9,67: um höchstens 3 % neben dem Zufallsbaum |

**Lesart.** (1) Bei zufälliger Folge ist der naive Baum bei der mittleren Tiefe nicht schlechter als der Zufallsbaum (12,25 gegen 12,36), liegt aber rund ein Drittel über AVL und Rot-Schwarz (9,22 und 9,27); bei der Höhe liegt er doppelt so hoch: 24 gegen 12 (AVL), alles bei n = 2000. (2) Bei aufsteigender Folge wird er zum Pfad; Rot-Schwarz ist dann **nicht** gleich AVL, und die Höhe hängt am Verfahren (18, 15 oder 10 bei n = 2000). (3) Ein paar Vertauschungen genügen nicht: bei s = 400 liegt der naive Baum noch +93 % über dem Zufallsbaum, bei s = n (2000) +5 %; dazwischen ist nichts gemessen. (4) Splay lernt Zugriffshäufigkeiten (Zipf, zeitliche Nähe) und liegt bei stark ungleichen Häufigkeiten (Zipf ab s = 1, zeitliche Nähe) in Vergleichen unter AVL, bei Zipf s = 0 und 0,5 (gleiche und schwach ungleiche Häufigkeiten) darüber; bei aufsteigenden Rundläufen, wo ebenfalls jeder Schlüssel gleich oft vorkommt, liegt Splay dagegen unter AVL (5,37 gegen 9,26). Splay zahlt aber bei jedem Zugriff Rotationen: in Vergleichen + Rotationen ist der Vorsprung kleiner oder weg. (5) Beim Löschen hängt das Vorzeichen an der Größe und der Regel.

## Befunde und Korrekturen

Abweichungen von der Planung, die vor dem Bau stand (alles neu gemessen, anderer Generator, Plattform Windows und Linux). **Entscheidungskriterium vor dem Lauf:** eine Aussage der Planung gilt als bestätigt, wenn die Neumessung dasselbe Vorzeichen und dieselbe Größenordnung zeigt; sonst wird der Text geändert, nicht die Messung.

* **Splay nur in Vergleichen war unvollständig.** Die Planung zählte beim Splay-Baum nur Vergleiche. Gemessen sind beide Einheiten: Zipf s = 1: Splay 8,76 Vergleiche **und** 7,76 Rotationen gegen AVL 9,14 (ohne Rotation beim Zugriff). In Vergleichen liegt Splay unter AVL in 7 von 10 Zugriffsmustern, in Vergleichen + Rotationen nur in 4.
* **Treap bei zufälliger Folge liegt bei der Höhe nicht klein.** Die Treap-Höhe ist die des Zufallsbaums (23,4 gegen 24,1 für den naiven Baum, n = 2000), nicht die von AVL (12,1).
* **Vertauschungen:** die Vormessung hatte 8 Folgen je Zelle (der Mittelwert bei s = 5 war damit zu breit); hier sind es 100: s = 5 gibt 512,8 ± 14,1 bei Einzelfolgen von 206,9 bis 868,2. Der Abstand zum Zufallsbaum ist bei s = n +5,0 % und bei s = 4 n +0,4 % (die Planung nannte etwa 6 % und 3 %).
* **Nullpunkt der Tiefe:** die Verhältnisse 1,35 bis 1,38 gelten für Wurzel = Tiefe 0; mit Vergleichen (Tiefe + 1) sind es 1,29 bis 1,36. Vergleiche = besuchte Knoten.
* **Löschen, Vorzeichen:** die Planung sagte bei n = 64 „kein Fall“. Gemessen ist die Regel „immer Nachfolger“ dort **unter** dem Zufallsbaum (−5,0 %, 40 Folgen), bei n = 256 und 512 darüber (+4,6 % und +17,5 %); der Münzwurf liegt in allen vier Größen darunter. Der Verlauf über die Runden ist nicht monoton (bei n = 512 fällt die mittlere Tiefe nach 0,25 n² Runden auf 8,78, steigt nach n² auf 11,38). Der Treap bleibt per Konstruktion gleich: das ist eine Kontrolle der Messung, kein Befund.
* **Rot-Schwarz:** zwei Verfahren, zwei Formen (aufsteigend 1 bis 7: Höhe 3 gegen 2). „Rot-Schwarz ist schlechter als AVL“ stimmt bei aufsteigender Folge deutlich, bei zufälliger Folge nur bei der Höhe und dort leicht (12,7 gegen 12,1 bei n = 2000); bei der mittleren Tiefe liegen beide nahe beieinander (9,27 und 9,22).
* **Zugriffe, Optimum:** die Zuordnung Rang → Schlüssel verschiebt das Optimum innerhalb eines Bandes von 0,50 Breite (Zipf s = 1: Band 5,58 bis 6,08 über 20 Zuordnungen); die Tabelle zeigt Band und die verwendete Zuordnung (5,95). Der Zufallsbaum bei n = 1023 hat exakt 12,03 Vergleiche je Zugriff (der Plan nannte ein Mittel über 10 Bäume).
* **Gestrichen:** der Entropie-Teil (Entropie-Falle, H/log₂3) gehört zum Stück `huffman-demo`; hier nur der Name. Der Treap steht in Experiment 4 nicht als eigene Spalte: seine Zugriffskosten sind die des exakten Zufallsbaums.
* **Knuth-DP:** Kopie der Einheiten des Stücks `huffman-demo` ohne die Regeln „gewicht“ und „gierig“, geprüft gegen die Handwerte w = (1; 1; 1; 3; 6; 8)/20 (Optimum 39/20, vollständiger Baum 51/20) und die Aufzählung aller Bäume.

## Ehrliche Grenzen

**Annahmen**
* Alle Daten sind erfunden: Schlüssel sind Ränge, Zugriffe nach Zipf oder zeitlicher Nähe, Zufallsgenerator SplitMix64 mit festem Zufalls-Seed.
* Paarweise verschiedene Schlüssel; ein doppelter Schlüssel wird abgelehnt, nicht gezählt.
* Gezählt werden Vergleiche, Rotationen und Umfärbungen, **keine Sekunden**.

**Grenzen**
* Gemessen sind die gezeigten Zellen (Reihenfolge, n, Muster, Löschregel); jedes Verdikt gilt nur für seine Zelle, keine Verallgemeinerung über sie hinaus.
* Nicht gemessen: erfolglose Suchen, Löschen in AVL- und Rot-Schwarz-Bäumen, B-Bäume, Zeigerverfolgung im Cache, Duplikate.
* Experiment 4 misst n = 1023 mit einer Zuordnung je Exponent und einer Folge je Muster; das Band des Optimums über 20 Zuordnungen zeigt, wie viel die Zuordnung ausmacht.

**Bekannte Probleme und Unsicherheiten**
* Quellen der Literaturwerte: 4,311 nach Devroye 1987 (Einleitung gelesen); die zweite Höhenkonstante 1,953 nach Reed, zitiert nach Morin, *Open Data Structures*, 7.3; die Schranke 2 log₂(n+1) − 1 für Rot-Schwarz nach Demaine und Leiserson, MIT 6.046J, Vorlesung 10; das Zugriffslemma nach Sleator und Tarjan 1985. Die Demo prüft diese Werte und Schranken nur an Instanzen. <!-- lint-ok: dezimalpunkt -->
* Die Anzeige auf dem Telefon und die Bedienung per Mausklick im Browser sind nicht getestet (nur Streamlit-AppTest); Linux wird erst von der CI geprüft.

## Verifikation

Die Suite hat 260 Tests (`pytest tests`).

- **Bäume gegen unabhängige Fassungen:** Form, Rotationen und Umfärbungen von Treap, AVL, Rot-Schwarz (Lehrbuch gegen Knotenobjekte mit Sentinel, Okasaki gegen eine funktionale Kopie) und Splay gegen Tupel-Fassungen; Treap-Form gegen den Cartesian Tree der Prioritäten; Zugriffslemma; absichtliche Fehler (AVL ohne Doppelrotation, Rot-Schwarz ohne Fall) werden gefunden (`tests/test_oracle_trees.py`, `tests/reference_trees.py`).
- **Exakte Größen:** Aufzählung aller Einfügereihenfolgen (n ≤ 8), Rekursion in Brüchen, Höhenverteilung gegen die FFT-Fassung, AVL-Höhen aus der Definition (`tests/test_oracle_exact.py`).
- **Knuth-DP:** gegen die Aufzählung aller Suchbäume und die Handwerte (39/20, 51/20); Gleitkomma-Reihenfolge festgeschrieben (`tests/test_oracle_knuth.py`).
- **Löschen:** Hibbard gegen die Tupel-Fassung, Treap-Löschen gegen die Definition (`tests/test_oracle_delete.py`).
- **Handbeispiele** (Schlüssel 1 bis 7 aufsteigend in jeder Struktur) in `tests/test_hand.py`; **Verdikte** an von Hand gesetzten Werten, jeder Zweig und jede genannte Zahl (`tests/test_verdicts.py`).
- **Zahlen dieser README:** `tests/test_claims.py` rechnet jede Zahl nach; die eingefrorenen Tabellen werden mit `tools/sbg_make_tables.py --check` komplett neu berechnet und verglichen, die schnellen Blöcke zusätzlich in `tests/test_tables.py`.
- **Presets und Layout:** vollständig, innerhalb der Reglergrenzen, ein Fall ohne Effekt, jeder Regler in `SETTING_SPECS`, jedes Preset setzt jeden Regler (`tests/test_presets.py`, `tests/test_layout.py`).
- **Oberfläche:** AppTest-Rauchtest (jeder Button, jede Auswahl, Ränder), Footer, Laufzeit-Importe, Aktualisierung der Hilfsmodule (`tests/test_app.py`, `tests/test_footer.py`, `tests/test_runtime_imports.py`, `tests/test_modul_frisch.py`).
- **Zufall:** `sbg_rng.py` ist eine Kopie der Vorlage mit gespeichertem Hash (`tests/test_scenario.py`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `sbg_constants.py` | Regler-Grenzen, feste Zufalls-Seeds, Farben, Presets |
| `sbg_delete.py` | Löschläufe (Experiment 5) |
| `sbg_evaluation.py` | Experimente und Verdikte als reine Funktionen |
| `sbg_exact.py` | exakte Größen des Zufallsbaums, Schranken, FFT-Rekursion |
| `sbg_knuth.py` | Knuth-DP (statisch optimaler Suchbaum) |
| `sbg_layout.py` | Fester Kopf (Stylesheet) |
| `sbg_orders.py` | Einfügereihenfolgen, Zipf-Gewichte, Zugriffsfolgen |
| `sbg_presets.py` | Adresszeile, Presets, Zufalls-Seed-Button |
| `sbg_rng.py` | SplitMix64 (Kopie der Vorlage, Hash im Test) |
| `sbg_stats.py` | Mittel, Standardfehler, Zahlenformat |
| `sbg_tables.py` | eingefrorene Tabellen und ihr Vergleich |
| `sbg_texts.py` | feste Texte der App |
| `sbg_trees.py` | naiver Baum, Treap, AVL, Rot-Schwarz (zwei Verfahren), Splay, Prüfer |
| `sbg_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `data/sbg_tables.json` | die eingefrorenen Tabellen |
| `tools/sbg_make_tables.py` | erzeugt oder prüft (`--check`) die Tabellen |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Orakel, Handbeispiele, Verdikte, Zahlen der README, Tabellen, Presets, Layout, AppTest, Footer, Importe |

## Bewusst nicht umgesetzt

* **B-Bäume, erfolglose Suchen, Löschen in AVL- und Rot-Schwarz-Bäumen:** ändern die Zähleinheiten und sind nicht gemessen.
* **Entropie als Untergrenze:** gehört zu `huffman-demo`.
* **Zeitmessung:** gezählt werden Vergleiche, Rotationen und Umfärbungen, nicht Sekunden.
* **Zip-Bäume, Skip-Listen, Tango-Bäume:** nicht umgesetzt.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Tabellen prüfen: `python tools/sbg_make_tables.py --check`.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
