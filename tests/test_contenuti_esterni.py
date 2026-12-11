"""Privacy dell'anteprima e dell'export PDF (3.4.4): contenuti esterni bloccati finché l'utente non sceglie,
barra «Mostra in questa mail / Mostra sempre / Blocca di nuovo», file:// e meta refresh sempre bloccati,
mail grandi (file temporaneo), JavaScript spento. Un piccolo server HTTP locale registra le richieste ricevute."""
import os
import sys
import threading
import http.server
from _comune import carica, cartella_temp, Esito

richieste = []


class Server(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        richieste.append(self.path)
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self.end_headers()
        self.wfile.write(b"GIF89a\x01\x00\x01\x00\x00\x00\x00;")

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}"

P = carica()
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer, QEventLoop, QUrl

app = QApplication(sys.argv[:1])
es = Esito()
CHIAVE = "privacy/contenuti_esterni"
precedente = P.impostazioni().value(CHIAVE, None)       # la scelta dell'utente si rimette com'era alla fine


def attendi(ms):
    ciclo = QEventLoop()
    QTimer.singleShot(ms, ciclo.quit)
    ciclo.exec()


try:
    P.impostazioni().setValue(CHIAVE, False)
    vista = P.CustomWebEngineView()
    barra = P.BarraContenutiEsterni(vista)
    vista.show()
    tmp = cartella_temp("esterni")
    locale = os.path.join(tmp, "segreto.png")
    open(locale, "wb").write(b"x")
    html = (f'<html><body>ciao<img src="{URL}/pixel.gif?letto=1"><link rel=stylesheet href="{URL}/stile.css">'
            f'<img src="{QUrl.fromLocalFile(locale).toString()}"><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw="></body></html>')

    vista.setHtml(html); attendi(3000)
    es.controlla("di base nessuna richiesta al server esterno", richieste == [])
    es.controlla("barra visibile con «Mostra in questa mail» e «Mostra sempre»",
                 barra.isVisible() and barra.b_mostra.isVisible() and barra.b_sempre.isVisible() and not barra.b_blocca.isVisible())
    es.controlla(f"conteggio dei bloccati (solo http/https): «{barra.testo.text()[:50]}…»", "bloccato 2 " in barra.testo.text())

    barra.b_mostra.click(); attendi(3000)
    es.controlla("«Mostra in questa mail» carica il pixel", any("pixel" in r for r in richieste))
    es.controlla("dopo il consenso la barra sparisce", not barra.isVisible())
    es.controlla("file:// mai caricato", not any("segreto" in r for r in richieste))

    richieste.clear(); vista.setHtml(html); attendi(2500)
    es.controlla("la mail successiva è di nuovo bloccata", richieste == [] and barra.isVisible())

    barra.b_sempre.click(); attendi(2500)
    es.controlla("«Mostra sempre» carica e salva la scelta", any("pixel" in r for r in richieste) and P.contenuti_esterni_sempre())
    richieste.clear(); vista.setHtml(html); attendi(2500)
    es.controlla("con «Mostra sempre» la mail successiva carica da sola", any("pixel" in r for r in richieste))
    es.controlla("barra con «Blocca di nuovo»", barra.isVisible() and barra.b_blocca.isVisible() and not barra.b_mostra.isVisible())
    barra.b_blocca.click(); richieste.clear(); attendi(2500)
    es.controlla("«Blocca di nuovo» blocca e toglie la scelta", richieste == [] and not P.contenuti_esterni_sempre())

    richieste.clear()
    vista.setHtml(f'<html><head><meta http-equiv="refresh" content="0;url={URL}/pagina"></head><body>x</body></html>')
    attendi(2500)
    es.controlla("meta refresh verso una pagina remota bloccato", richieste == [])

    grande = os.path.join(tmp, "grande.html")
    open(grande, "w", encoding="utf-8").write("<html><body>" + "a" * 600000 + f'<img src="{URL}/grande.gif"></body></html>')
    richieste.clear(); vista.load(QUrl.fromLocalFile(grande)); attendi(3000)
    es.controlla("mail grande (file temporaneo) bloccata", richieste == [] and barra.isVisible())
    barra.b_mostra.click(); attendi(3000)
    es.controlla("mail grande mostrata dopo il consenso", any("grande" in r for r in richieste))

    P.impostazioni().setValue(CHIAVE, True)              # anche con i contenuti esterni consentiti
    vista.setHtml('<img src="data:x" onerror="document.title=\'JS\'"><p>t</p>'); attendi(2500)
    es.controlla("JavaScript spento nell'anteprima", vista.page().title() != "JS")
    P.impostazioni().setValue(CHIAVE, False)

    eml = os.path.join(tmp, "m.eml")
    open(eml, "w", encoding="utf-8").write(
        "From: a@example.com\nTo: b@example.com\nSubject: prova\nDate: Thu, 10 Dec 2026 10:00:00 +0100\nMIME-Version: 1.0\n"
        f"Content-Type: text/html; charset=utf-8\n\n<html><body>ciao<img src=\"{URL}/export.gif\"></body></html>\n")
    for consenti in (False, True):
        richieste.clear()
        uscita = cartella_temp("export")
        esportatore = P.MassPdfExporter([(0, eml, "10/12/2026")], uscita, None, consenti)
        ciclo = QEventLoop()
        rapporto = {}
        esportatore.finished.connect(lambda r: (rapporto.update(r), ciclo.quit()))
        esportatore.start(); ciclo.exec()
        pdf = [f for _r, _d, fs in os.walk(uscita) for f in fs if f.endswith(".pdf")]
        caricato = any("export" in r for r in richieste)
        es.controlla(f"export PDF {'con' if consenti else 'senza'} consenso: PDF creato, contenuto esterno "
                     f"{'caricato' if consenti else 'bloccato'}", len(pdf) == 1 and caricato == consenti and not rapporto.get("errori"))
finally:
    if precedente is None:
        P.impostazioni().remove(CHIAVE)
    else:
        P.impostazioni().setValue(CHIAVE, precedente)
es.fine()
