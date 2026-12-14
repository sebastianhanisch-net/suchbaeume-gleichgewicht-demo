"""Konstanten: Regler-Grenzen, Auswahllisten, feste Zufalls-Seeds, Farben und Presets.

Zufalls-Seeds sind nach Zweck getrennt (Reihenfolgen, Treap-Prioritäten, Zuordnung Rang -> Schlüssel, Zugriffsfolgen, Löschläufe): wer eine Messung wiederholt, ändert nur
den Zufalls-Seed des Zwecks. Die eingefrorenen Tabellen (data/sbg_tables.json) hängen an diesen festen Werten und nicht am Regler „Zufalls-Seed“ der Seitenleiste."""

# --- Zufalls-Seeds der eingefrorenen Tabellen ------------------------------------------------------------------------------------------
SEED_ORDER = 11_000_000       # Einfügereihenfolgen: + Nummer der Folge
SEED_DISORDER = 11_100_000    # Vertauschungen und Blöcke (Experiment 2)
SEED_PRIO = 12_000_000        # Treap-Prioritäten
SEED_ASSIGN = 21_000_000      # Zuordnung Rang -> Schlüssel (Experiment 4)
SEED_ACCESS = 24_000_000      # Zugriffsfolgen
SEED_DELETE = 31_000_000      # Löschläufe (Experiment 5): + Nummer der Folge

# --- Experiment 1: Reihenfolge ------------------------------------------------------------------------------------------------------------
STRUKTUREN_UI = ("naiv", "treap", "avl", "rb", "rb_okasaki", "splay")
STRUKTUR_NAMEN = {
    "naiv": "Naiver Suchbaum",
    "treap": "Treap",
    "avl": "AVL-Baum",
    "rb": "Rot-Schwarz (Lehrbuch)",
    "rb_okasaki": "Rot-Schwarz (Okasaki)",
    "splay": "Splay-Baum",
}
N_ORDER_MIN = 3
N_ORDER_MAX = 1000
N_DRAW_MAX = 31                     # bis hierher wird der Baum gezeichnet
ORDER_FOLGEN_LIVE = 8               # Folgen je Zelle bei zufälligen Reihenfolgen (live)
ORDER_FOLGEN_TABLE = {"zufällig": 20}   # Folgen je Zelle der eingefrorenen Tabelle; alles Zufällige sonst 8, Deterministisches 1
ORDER_FOLGEN_TABLE_DEFAULT = 8
N_TABLE = 2000                      # eingefrorene Tabelle der Reihenfolgen
N_TABLE_BIG = 20_000                # eingefrorene Zeilen für große n (ohne naiv bei sortierter Folge: Pfad, n (n - 1) / 2 Vergleiche)
BIG_FOLGEN = {"zufällig": 4, "aufsteigend": 1, "Zickzack klein/groß": 1}

# --- Experiment 2: wie viel Zufall --------------------------------------------------------------------------------------------------------
UNORDNUNG_MODI = ("Vertauschungen", "Blöcke")
S_SWAP_OPTIONS = (0, 5, 20, 100, 400, 2000, 8000, 40000)
BLOCK_OPTIONS = (2, 8, 32, 128, 512, 2000)
N_DISORDER = 2000
DISORDER_FOLGEN = 100               # Folgen je Zelle (die Vormessung hatte 8: zu breit)
DISORDER_TREAP_FOLGEN = 8

# --- Experiment 3: Zufallsbaum exakt ----------------------------------------------------------------------------------------------------
N_EXACT_OPTIONS = (10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 131072)
CURVE_N = (10, 14, 20, 30, 45, 70, 100, 150, 220, 330, 500, 700, 1000, 1500, 2200, 3300, 5000, 7000, 10000, 15000, 22000, 33000, 50000, 70000, 100000, 131072)
N_MC_MAX = 3000                     # Monte Carlo (100 Bäume) und exaktes Histogramm live bis hierher
MC_TREES = 100
LITERATUR_ALPHA = 4.311             # Höhe ~ alpha ln n - beta ln ln n (Reed 2003, Devroye; Lesestufe S: Suchtreffer, nicht am Original gelesen)
LITERATUR_BETA = 1.953

# --- Experiment 4: Zugriffsmuster ---------------------------------------------------------------------------------------------------------
ACCESS_N = 1023
ACCESS_MUSTER = (
    "gleichverteilt (Zipf s = 0)",
    "Zipf s = 0,5",
    "Zipf s = 1",
    "Zipf s = 1,5",
    "Zipf s = 2",
    "aufsteigende Rundläufe",
    "zeitliche Nähe q = 0,9, w = 8",
    "zeitliche Nähe q = 0,9, w = 64",
    "zeitliche Nähe q = 0,99, w = 8",
    "keine zeitliche Nähe (q = 0, w = 8)",
)
ZIPF_S2 = {"gleichverteilt (Zipf s = 0)": 0, "Zipf s = 0,5": 1, "Zipf s = 1": 2, "Zipf s = 1,5": 3, "Zipf s = 2": 4}
TEMPORAL = {
    "zeitliche Nähe q = 0,9, w = 8": (0.9, 8),
    "zeitliche Nähe q = 0,9, w = 64": (0.9, 64),
    "zeitliche Nähe q = 0,99, w = 8": (0.99, 8),
    "keine zeitliche Nähe (q = 0, w = 8)": (0.0, 8),
}
ACCESS_WARM_FACTOR = 30             # Warmlauf des Splay-Baums: 30 n Zugriffe
ACCESS_MEASURE = 60_000             # Zugriffe der Messung (10 Blöcke)
TEMPORAL_ACCESSES = 200_000
TEMPORAL_WARM = 10_000
ACCESS_ASSIGNMENTS = 20             # Zuordnungen Rang -> Schlüssel für das Band des Optimums
AVL_TREES = 10                      # Einfügefolgen für den statischen AVL-Wert

# --- Experiment 5: Löschen --------------------------------------------------------------------------------------------------------------
DELETE_REGELN = ("nachfolger", "muenzwurf", "treap")
N_DELETE_OPTIONS = (64, 128, 256, 512)
DELETE_FOLGEN = {64: 40, 128: 24, 256: 16, 512: 8}
DELETE_MARKEN_FAKTOR = {64: (0, 0.25, 1, 2, 4, 8, 16), 128: (0, 0.25, 1, 2, 4, 8, 16), 256: (0, 0.25, 1, 2, 4, 8), 512: (0, 0.25, 1, 2, 4)}
DELETE_LIVE_N = 64
DELETE_LIVE_FOLGEN = 4
DELETE_LIVE_FAKTOR = 2

# --- Standardwerte, Seed, Farben -----------------------------------------------------------------------------------------------------------
DEFAULT_STRUKTUR = "naiv"
DEFAULT_REIHENFOLGE = "aufsteigend"
DEFAULT_N_ORDER = 31
DEFAULT_UNORDNUNG_MODUS = "Vertauschungen"
DEFAULT_S_SWAP = 5
DEFAULT_BLOCK = 32
DEFAULT_N_EXACT = 1000
DEFAULT_MUSTER = "gleichverteilt (Zipf s = 0)"
DEFAULT_REGEL = "nachfolger"
DEFAULT_N_DELETE = 256
DEFAULT_SEED = 7
SEED_MAX = 999_999

COLOR_NAIV = "#9a9a9a"
COLOR_TREAP = "#b279a2"
COLOR_AVL = "#2F6B65"
COLOR_RB = "#d1495b"
COLOR_OKASAKI = "#e8985e"
COLOR_SPLAY = "#4c78a8"
COLOR_OPT = "#222222"
COLOR_LINE = "#4c78a8"
STRUKTUR_FARBEN = {"naiv": COLOR_NAIV, "treap": COLOR_TREAP, "avl": COLOR_AVL, "rb": COLOR_RB, "rb_okasaki": COLOR_OKASAKI, "splay": COLOR_SPLAY}

# --- Presets: jedes setzt ALLE Regler (was nicht genannt ist, auf den Standardwert) ----------------------------------------------------
PRESETS = {
    "Kundennummern aufsteigend": {},
    "Zufällige Reihenfolge": {"reihenfolge": "zufällig", "n_order": 100},
    "Fast sortiert": {"reihenfolge": "aufsteigend + n/10 Vertauschungen", "n_order": 300, "s_swaps": 5},
    "Rot-Schwarz: zwei Verfahren": {"struktur": "rb_okasaki", "reihenfolge": "aufsteigend", "n_order": 31},
    "Zufallsbaum mit n = 100 000": {"n_exact": 100000},
    "Zugriffe nach Zipf s = 1": {"muster": "Zipf s = 1"},
    "Löschen: immer Nachfolger (n = 512)": {"regel": "nachfolger", "n_delete": 512},
    "Löschen: Münzwurf (n = 256)": {"regel": "muenzwurf", "n_delete": 256},
    "Löschen bei n = 64": {"regel": "nachfolger", "n_delete": 64},
    "Löschen: Treap (Kontrolle, n = 256)": {"regel": "treap", "n_delete": 256},
}
PRESET_HELP = {
    "Kundennummern aufsteigend": "Der naive Baum bekommt Schlüssel in aufsteigender Reihenfolge, wie Kundennummern in der Anlagereihenfolge: er wird ein Pfad. Alle anderen Regler stehen auf ihren Standardwerten.",
    "Zufällige Reihenfolge": "Zufällig gemischte Reihenfolge, n = 100: Der naive Baum ist hier ein Zufallsbaum, bei der mittleren Tiefe also nicht schlechter als dieser (Fall ohne Effekt gegenüber dem Zufallsbaum). Gegen AVL und Rot-Schwarz (Lehrbuch) liegt er trotzdem höher: bei n = 2000 sinkt die mittlere Tiefe von 12,25 auf 9,22 (AVL) bzw. 9,27, die Höhe von 24,1 auf 12,1 bzw. 12,7; der Treap ändert die mittlere Tiefe nicht.",
    "Fast sortiert": "Aufsteigende Folge mit n/10 Vertauschungen bei n = 300 (Experiment 1); Experiment 2 steht auf 5 Vertauschungen in 2 000 Schlüsseln.",
    "Rot-Schwarz: zwei Verfahren": "Dieselbe aufsteigende Folge, Rot-Schwarz nach Okasaki gezeichnet; die Tabelle zeigt auch das Lehrbuchverfahren: die Formen unterscheiden sich.",
    "Zufallsbaum mit n = 100 000": "Experiment 3 bei n = 100 000: exakte mittlere Tiefe und Höhe des Suchbaums aus zufälliger Einfügefolge.",
    "Zugriffe nach Zipf s = 1": "Experiment 4: Zugriffshäufigkeiten nach Zipf mit Exponent 1, n = 1 023 Schlüssel; Splay gegen AVL gegen das Knuth-Optimum, jeweils in Vergleichen und Rotationen.",
    "Löschen: immer Nachfolger (n = 512)": "Experiment 5: Hibbard-Löschen mit fester Nachfolger-Regel bei n = 512: die mittlere Tiefe liegt über dem Zufallsbaum.",
    "Löschen: Münzwurf (n = 256)": "Experiment 5: Nachfolger oder Vorgänger je mit Wahrscheinlichkeit 1/2 bei n = 256: der Baum wird flacher als der Zufallsbaum.",
    "Löschen bei n = 64": "Experiment 5 bei kleinem Baum (n = 64): die Nachfolger-Regel liegt dort unter dem Zufallsbaum, mit dem umgekehrten Vorzeichen wie bei n = 512.",
    "Löschen: Treap (Kontrolle, n = 256)": "Experiment 5: der Treap bleibt per Konstruktion ein Zufallsbaum; ein Fall ohne Effekt, zugleich die Kontrolle der Messung.",
}
