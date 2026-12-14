"""Gemeinsame Einrichtung: Wurzelordner der Demo im Importpfad, kein Bytecode (die Läufe bleiben sauber)."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
