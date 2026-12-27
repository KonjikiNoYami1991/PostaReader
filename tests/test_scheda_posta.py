"""Finestra vera, senza schermo: elenco oltre le 500 mail, ricerca con gli accenti, indice lasciato a metà da un blocco,
conferma prima di aprire un allegato pericoloso."""
import os
import sys
import time

from _comune import Esito, carica, cartella_temp, scrivi_file

m = carica()
es = Esito()
app = m.QApplication(sys.argv[:1])
TESTA = "From: anna@prova.example\r\nTo: bruno@prova.example\r\nDate: Tue, 01 Dec 2026 10:00:00 +0100\r\n"


def attendi(condizione, secondi=60):
    fine = time.time() + secondi
    while time.time() < fine and not condizione():
        app.processEvents()
        time.sleep(0.01)
    return condizione()


d = cartella_temp("scheda")
for i in range(520):
    scrivi_file(os.path.join(d, "Inbox", f"{i}.eml"), TESTA + f"Subject: {'Attività' if i == 7 else 'Mail'} {i}\r\n\r\nciao\r\n")
m.DatabaseManager(os.path.join(d, m.NOME_DB)).close()            # indice vuoto: blocco durante la prima indicizzazione

finestra = m.PostaReaderApp()
finestra.carica_cartella_in_tab(d)
scheda = finestra.tabs.widget(finestra.tabs.count() - 1)
attendi(lambda: scheda.worker is not None and not scheda.worker.isRunning() and scheda.pannello_idx is None)
scheda.esegui_ricerca("")
es.controlla(f"indice rimasto vuoto: rifatto da solo; elenco parziale dichiarato «{scheda.lbl_risultati.text()}»",
             scheda.lbl_risultati.text() == "500 di 520 mail")
scheda.esegui_ricerca("ATTIVITÀ")
es.controlla(f"«ATTIVITÀ» trova «Attività» ({scheda.lbl_risultati.text()})", scheda.lbl_risultati.text() == "1 mail")

pericolosa = scrivi_file(os.path.join(cartella_temp("exe"), "a.eml"), TESTA + "Subject: x\r\nContent-Type: application/octet-stream\r\n"
                         f'Content-Disposition: attachment; filename="{"a" * 146}.exe.pdf{"x" * 16}"\r\n\r\nMZ')
domande, aperti = [], []
m.QMessageBox.warning = lambda *a, **k: domande.append(a[1]) or m.QMessageBox.StandardButton.No
m.apri_esterno = lambda p: aperti.append(p) or True
scheda.apri_allegati(scheda._nomi_allegati(pericolosa), eml_path=pericolosa)
es.controlla(f"nome che accorciato diventa .exe: si chiede conferma, con «No» non si apre {domande}", len(domande) == 1 and not aperti)
finestra.close()
print("TUTTO OK" if not es.errori else f"{es.errori} CONTROLLI FALLITI", flush=True)
os._exit(1 if es.errori else 0)                                  # senza aspettare la chiusura di Chromium
