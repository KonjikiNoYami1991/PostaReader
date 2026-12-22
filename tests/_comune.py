"""Funzioni comuni alle prove: carica PostaReader.py dalla radice del repository, cartelle temporanee, esito.

Le prove girano senza finestre (QT_QPA_PLATFORM=offscreen) e non toccano la posta dell'utente: ogni prova crea
i propri dati in una cartella temporanea. Esito: codice di uscita 0 se tutti i controlli passano, 1 altrimenti.
"""
import os
import sys
import time
import atexit
import shutil
import sqlite3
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


def fuso_locale(nome):
    """Fissa il fuso orario del processo (solo Linux e macOS). Falso su Windows: lì resta quello del computer."""
    if not hasattr(time, "tzset"):
        return False
    os.environ["TZ"] = nome
    time.tzset()
    return True


def scrivi_file(percorso, dati):
    """Scrive testo (UTF-8, a capo lasciati come sono) o byte, creando le cartelle che mancano."""
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, "wb") as f:
        f.write(dati.encode("utf-8") if isinstance(dati, str) else dati)
    return percorso


def indicizza(modulo, cartella):
    """Crea l'indice di una cartella pronta. -> (righe di «emails», righe di «elementi») come liste di dizionari."""
    db = os.path.join(cartella, modulo.NOME_DB)
    modulo.DatabaseManager(db).close()
    modulo.IndexerWorker(cartella, db).run()
    c = sqlite3.connect(db)
    c.row_factory = sqlite3.Row
    esito = tuple([dict(r) for r in c.execute(f"SELECT * FROM {t} ORDER BY id")] for t in ("emails", "elementi"))
    c.close()
    return esito


class Esito:
    def __init__(self):
        self.errori = 0

    def controlla(self, descrizione, condizione):
        print(("OK   " if condizione else "ERR  ") + descrizione, flush=True)
        if not condizione:
            self.errori += 1
        return bool(condizione)

    def difetto_noto(self, descrizione, condizione):
        """Difetto già segnalato e non ancora corretto: 'condizione' è il comportamento giusto, oggi falso.
        Non fa fallire la prova, ma si vede nel riepilogo. Quando il programma viene corretto la prova fallisce
        apposta: basta trasformare la chiamata in controlla()."""
        if condizione:
            print(f"ERR  difetto noto ora corretto, usare controlla(): {descrizione}", flush=True)
            self.errori += 1
        else:
            print(f"NOTO {descrizione}", flush=True)

    def fine(self):
        print("TUTTO OK" if not self.errori else f"{self.errori} CONTROLLI FALLITI", flush=True)
        sys.exit(1 if self.errori else 0)


def salta(motivo):
    print(f"SALTATA: {motivo}")
    sys.exit(0)
