"""Funzioni comuni alle prove: carica PostaReader.py dalla radice del repository, cartelle temporanee, esito.

Le prove girano senza finestre (QT_QPA_PLATFORM=offscreen) e non toccano la posta dell'utente: ogni prova crea
i propri dati in una cartella temporanea. Esito: codice di uscita 0 se tutti i controlli passano, 1 altrimenti.
"""
import os
import sys
import atexit
import shutil
import tempfile
import importlib.util

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORGENTE = os.path.join(RADICE, "PostaReader.py")

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() == 0:
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--no-sandbox")   # Chromium non parte come root con la sandbox


def carica():
    """Importa PostaReader.py come modulo (senza avviare la finestra)."""
    spec = importlib.util.spec_from_file_location("postareader", SORGENTE)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules["postareader"] = modulo          # serve alle dataclass del modulo
    spec.loader.exec_module(modulo)
    return modulo


def cartella_temp(nome):
    """Cartella temporanea, cancellata all'uscita (POSTAREADER_TENGO_TEMP=1 per tenerla e guardarci dentro)."""
    d = tempfile.mkdtemp(prefix=f"postareader-{nome}-")
    if not os.environ.get("POSTAREADER_TENGO_TEMP"):
        atexit.register(shutil.rmtree, d, True)
    return d


class Esito:
    def __init__(self):
        self.errori = 0

    def controlla(self, descrizione, condizione):
        print(("OK   " if condizione else "ERR  ") + descrizione, flush=True)
        if not condizione:
            self.errori += 1
        return bool(condizione)

    def fine(self):
        print("TUTTO OK" if not self.errori else f"{self.errori} CONTROLLI FALLITI", flush=True)
        sys.exit(1 if self.errori else 0)


def salta(motivo):
    print(f"SALTATA: {motivo}")
    sys.exit(0)
