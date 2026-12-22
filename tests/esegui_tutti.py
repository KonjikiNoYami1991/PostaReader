"""Esegue tutte le prove (tests/test_*.py), ognuna in un processo separato, e riassume l'esito.

Uso:  python tests/esegui_tutti.py            tutte le prove
      python tests/esegui_tutti.py firme zip  solo quelle il cui nome contiene una delle parole
Serve un Python con le dipendenze del programma (PyQt6, PyQt6-WebEngine, cryptography, pyhanko...).
"""
import os
import sys
import glob
import subprocess
import time

QUI = os.path.dirname(os.path.abspath(__file__))
filtri = [a.lower() for a in sys.argv[1:]]
prove = sorted(p for p in glob.glob(os.path.join(QUI, "test_*.py"))
               if not filtri or any(f in os.path.basename(p).lower() for f in filtri))
ambiente = dict(os.environ, QT_QPA_PLATFORM=os.environ.get("QT_QPA_PLATFORM", "offscreen"), PYTHONIOENCODING="utf-8")
esiti, difetti = [], []
for prova in prove:
    nome = os.path.basename(prova)
    print(f"\n===== {nome}", flush=True)
    inizio = time.time()
    r = subprocess.run([sys.executable, prova], env=ambiente, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace", timeout=600)
    # solo le righe delle prove: Chromium e Qt scrivono molto rumore sullo stesso canale
    righe = [r_ for r_ in r.stdout.splitlines() if r_.startswith(("OK ", "ERR", "NOTO ", "TUTTO", "SALTATA", "Traceback", "  File", "    "))
             or "CONTROLLI FALLITI" in r_ or "Error" in r_.split(":")[0]]
    difetti += [f"{nome}: {r_[5:]}" for r_ in righe if r_.startswith("NOTO ")]
    print("\n".join(righe) if r.returncode == 0 else r.stdout)
    esiti.append((nome, r.returncode, time.time() - inizio))
print("\n===== RIEPILOGO")
for nome, codice, durata in esiti:
    print(f"{'OK ' if codice == 0 else 'ERR'}  {nome}  ({durata:.0f} s)")
if difetti:
    print(f"\nDIFETTI NOTI, ancora da correggere ({len(difetti)}):")
    print("\n".join(f"  - {d}" for d in difetti))
falliti = [n for n, c, _ in esiti if c]
print("TUTTE LE PROVE SUPERATE" if not falliti else f"PROVE FALLITE: {', '.join(falliti)}")
sys.exit(1 if falliti else 0)
