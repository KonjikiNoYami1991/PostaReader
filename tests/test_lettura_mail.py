"""Lettura delle mail difficili: allegati senza nome o «inline», corpo diviso in più parti, codifiche mancanti o errate,
storico, fascia PEC, ricerca, nomi pericolosi, estrazione degli allegati e indice interrotto."""
import csv
import email
import os
import re
import sqlite3
import unicodedata

from _comune import Esito, carica, cartella_temp, indicizza, scrivi_file

m = carica()
es = Esito()
TESTA = ("From: anna@prova.example\r\nTo: bruno@prova.example\r\nSubject: Prova\r\n"
         "Date: Tue, 01 Dec 2026 10:00:00 +0100\r\nMIME-Version: 1.0\r\n")
TESTO = "Content-Type: text/plain; charset=utf-8\r\n\r\n"


def leggi(dati):
    return email.message_from_bytes(dati if isinstance(dati, bytes) else dati.encode(), policy=m.POLICY_MAIL)


def composta(*parti, tipo="mixed", testa=TESTA):
    return (testa + f'Content-Type: multipart/{tipo}; boundary="B"\r\n\r\n' +
            "".join(f"--B\r\n{p}\r\n" for p in parti) + "--B--\r\n")


def nomi(msg, esporta=False):
    return [n for n, _p in m.allegati_da_msg(msg, esporta)]


# ---------- allegati ----------
inoltrata = "Content-Type: message/rfc822\r\n\r\nSubject: Offerta: rev/2\r\nFrom: c@prova.example\r\n\r\ncorpo interno"
msg = leggi(composta(TESTO + "ciao", inoltrata, inoltrata))
attesi = ["Offerta_ rev_2.eml", "Offerta_ rev_2 (1).eml"]
es.controlla(f"mail allegata senza nome: nome dall'oggetto, senza doppioni {nomi(msg)}", nomi(msg) == nomi(msg, True) == attesi)
es.controlla("mail allegata senza nome: contenuto leggibile", b"corpo interno" in m.payload_allegato(m.allegati_da_msg(msg)[0][1]))

pdf = ('Content-Type: application/pdf\r\nContent-Disposition: inline; filename="contratto.pdf"\r\nContent-ID: <c1@prova.example>\r\n'
       "Content-Transfer-Encoding: base64\r\n\r\nJVBERi0=")


def immagine(cid, dati, nome=""):
    return (f"Content-Type: image/png\r\nContent-ID: <{cid}>\r\n" + (f'Content-Disposition: inline; filename="{nome}"\r\n' if nome else "") +
            f"Content-Transfer-Encoding: base64\r\n\r\n{dati}")


pagina = 'Content-Type: text/html; charset=utf-8\r\n\r\n<img src="cid:image1"><img src="cid:image10"><img src="cid:logo%40x">'
msg = leggi(composta(pagina, immagine("image1", "AAAA", "uno.png"), immagine("image10", "BBBB", "dieci.png"),
                     immagine("logo@x", "CCCC", "logo.png"), immagine("altra", "DDDD", "foto.png"), pdf, tipo="related"))
es.controlla(f"«inline» con Content-ID: PDF e immagine non citata sì, immagini del corpo no {nomi(msg)}",
             nomi(msg) == nomi(msg, True) == ["foto.png", "contratto.pdf"])
es.controlla("immagini con identificativi simili o codificati: ognuna al suo posto",
             re.findall(r"base64,(\w+)", m.costruisci_html_mail(msg, "")) == ["AAAA", "BBBB", "CCCC"])

da_mac = unicodedata.normalize("NFD", "perizia città.pdf")
grezza = m.EmailMessage()
grezza["Subject"], grezza["From"] = "Perizia", "anna@prova.example"
grezza.set_content("in allegato")
for contenuto in (b"%PDF-1 primo", b"%PDF-1 secondo"):
    grezza.add_attachment(contenuto, maintype="application", subtype="pdf", filename=da_mac)
grezza.add_attachment(b"", maintype="application", subtype="pdf", filename="vuoto.pdf")
eml = scrivi_file(os.path.join(cartella_temp("mac"), "a.eml"), grezza.as_bytes())


class Scheda:
    current_eml_path = eml


Pannello = next(c for c in vars(m).values() if isinstance(c, type) and "_parti_allegati" in vars(c))
trovati = Pannello._parti_allegati(Scheda(), [m.nfc("perizia città (1).pdf")])
es.controlla("nome scritto da un Mac e doppio: si apre l'allegato giusto", [d for _n, d in trovati] == [b"%PDF-1 secondo"])

uscita = cartella_temp("allegati")
lavoro = m.AttachmentExtractorWorker([(1, eml), (2, eml + ".manca")], uscita)
lavoro.run()
es.controlla(f"salvataggio di massa: 2 salvati, problemi elencati {lavoro.errori}", len(os.listdir(uscita)) == 2 and len(lavoro.errori) == 2)

# ---------- corpo ----------
html = m.costruisci_html_mail(leggi(composta(TESTO + "PRIMA", immagine("x", "AAAA"), TESTO + "SECONDA")), "")
es.controlla("corpo in più parti di testo: si leggono tutte", "PRIMA" in html and "SECONDA" in html)
html = m.costruisci_html_mail(leggi(composta(
    "Content-Type: text/html\r\n\r\n<html><head><style>p{color:red}</style></head><body><p>UNO</p></body></html>",
    TESTO + "DUE < 3", "Content-Type: text/html\r\n\r\n<html><body><p>TRE</p></body></html>")), "")
es.controlla("corpo misto HTML e testo: tutto, nell'ordine e con lo stile",
             0 < html.find("UNO") < html.find("DUE &lt; 3") < html.find("TRE") and "p{color:red}" in html)
html = m.costruisci_html_mail(leggi(composta(TESTO + "SEMPLICE", "Content-Type: text/html\r\n\r\n<p>RICCA</p>", tipo="alternative")), "")
es.controlla("due versioni dello stesso testo: se ne mostra una sola", "RICCA" in html and "SEMPLICE" not in html)
html = m.costruisci_html_mail(leggi(composta(
    TESTO + "CORPO", 'Content-Type: text/plain; name="note.txt"\r\nContent-Disposition: inline; filename="note.txt"\r\n\r\nNOTE')), "")
es.controlla("un .txt allegato non finisce nel corpo", "CORPO" in html and "NOTE" not in html)

for dichiarata, vera in (("us-ascii", "utf-8"), ("us-ascii", "cp1252"), ("utf-8", "cp1252"), ("iso-8859-1", "cp1252"),
                         ("inventata", "utf-8"), ("", "cp1252")):
    tipo = f"Content-Type: text/plain; charset={dichiarata}\r\n" if dichiarata else ""
    msg = leggi((TESTA + tipo + "Content-Transfer-Encoding: 8bit\r\n\r\n").encode() + "perché città €".encode(vera))
    es.controlla(f"testo {vera} dichiarato «{dichiarata}»", m.testo_parte(msg) == "perché città €")
msg = leggi(b"Subject: x\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n" +
            "perché città".encode() + b"\xff fine")
es.controlla("UTF-8 con un byte rovinato: gli altri accenti restano", m.testo_parte(msg) == "perché città\ufffd fine")
for vera in ("utf-8", "cp1252"):
    msg = leggi("Subject: perché città\r\nFrom: Niccolò <n@prova.example>\r\n\r\n".encode(vera))
    es.controlla(f"intestazioni {vera} senza codifica", (msg["Subject"], str(msg["From"])) == ("perché città", "Niccolò <n@prova.example>"))

storico = m.testo_con_storico("Orari\nDa: Milano\nA: Roma\nDa: Napoli\nA: Bari\n------------\nfine")
es.controlla("campi ripetuti: nessuna riga persa", all(x in storico for x in ("Milano", "Roma", "Napoli", "Bari", "fine")))
es.controlla("una riga di trattini resta una riga di trattini", "------------" in storico and "&#8617;" not in storico)
storico = m.html_con_storico("<p>x</p>Da: Milano<br>A: Roma<br>Da: Napoli<br>A: Bari<br>")
es.controlla("campi ripetuti nell'HTML: nessuna riga persa", all(x in storico for x in ("Milano", "Roma", "Napoli", "Bari")))

# ---------- PEC ----------
falsa = m.costruisci_html_mail(leggi(TESTA + "X-Trasporto: posta-certificata\r\n" + TESTO + "paga"), "")
es.controlla("PEC senza firma del gestore: né spunta né verde, e lo dice",
             "&#10003;" not in falsa and m.P["ok"] not in falsa and "Manca la firma del gestore PEC" in falsa)
firma = 'Content-Type: application/pkcs7-signature; name="smime.p7s"\r\nContent-Transfer-Encoding: base64\r\n\r\nMAA='
busta = composta(TESTO + "busta", "Content-Type: message/rfc822; name=\"postacert.eml\"\r\nContent-Transfer-Encoding: base64\r\n"
                 'Content-Disposition: attachment; filename="postacert.eml"\r\n\r\n' +
                 m.base64.encodebytes(composta(TESTO + "testo originale", pdf).encode()).decode(), firma,
                 testa=TESTA + "X-Trasporto: posta-certificata\r\n")
html = m.costruisci_html_mail(leggi(busta), "")
es.controlla("PEC firmata: «dichiarata», firma non ancora verificata", "non è stata verificata" in html and "&#10003;" not in html)
es.controlla("postacert.eml in base64: messaggio e allegati leggibili", "testo originale" in html and nomi(leggi(busta)) == ["contratto.pdf"])
html = m.costruisci_html_mail(leggi(TESTA + "X-Ricevuta: errore-consegna\r\n" + TESTO + "x"), "")
es.controlla("ricevuta di errore: ✗ e non ✓", "&#10007;" in html and "&#10003;" not in html)

# ---------- nomi pericolosi, CSV ----------
for nome in ("a" * 146 + ".exe" + ".pdf" + "x" * 16, "setup.url", "guida.chm", "x.msc", "x.jnlp", "x.iso", "x.xll", "x.docm", "x.exe.p7m"):
    es.controlla(f"chiede conferma: {nome[:3]}…{nome[-24:]}", m.e_pericoloso(nome))
es.controlla("non chiede conferma per documenti comuni", not any(m.e_pericoloso(n) for n in ("a.pdf", "b.docx", "c.pdf.p7m", "senza")))
tabella = os.path.join(cartella_temp("csv"), "a.csv")
m.esporta_elementi([m.nuovo_elemento("contatto", '=HYPERLINK("http://x.example")', persone="+39 06 0000", luogo="-2+3+cmd")], tabella)
with open(tabella, encoding="utf-8-sig", newline="") as f:
    riga = list(csv.reader(f, delimiter=";"))[1]
es.controlla(f"CSV: formule rese testo, telefoni invariati {riga}", riga[1][:2] == "'=" and riga[4][:2] == "'-" and riga[5] == "+39 06 0000")

# ---------- indice e ricerca ----------
d = cartella_temp("indice")
scrivi_file(os.path.join(d, "Inbox", "1.eml"), TESTA + "Content-Type: text/html; charset=utf-8\r\n\r\n"
            "<style>.nascosto{}</style><p>Attività <b>s</b>egreta</p>")
scrivi_file(os.path.join(d, "Inbox", "2.eml"), TESTA.replace("anna@prova.example", '=?utf-8?q?a=0Ab?= <x@prova.example>') + "\r\nsconto 100%")
scrivi_file(os.path.join(d, "Inbox", "3.eml"), TESTA.replace("Prova\r", "=?utf-8?q?=ED=A0=80?=\r") + "\r\nx")
scrivi_file(os.path.join(d, "Keep", "n.json"),
            b'{"title":"Nota","textContent":"ciao \\ud83d","userEditedTimestampUsec":1700000000000000}')
quante = 3
if os.name == "posix" and m.sys.platform != "darwin":        # solo Linux ammette nomi di file che non sono UTF-8
    with open(os.path.join(os.fsencode(d), b"Inbox", b"citt\xe0.eml"), "wb") as f:
        f.write((TESTA + "\r\nx").encode())
    quante = 4
mail, elementi = indicizza(m, d)
es.controlla(f"nessuna mail saltata: {len(mail)} su {quante}", len(mail) == quante)
es.controlla("i percorsi salvati portano ai file", all(os.path.exists(os.path.join(d, m.percorso_da_db(r["file_path"]))) for r in mail))
es.controlla("nota con un'emoji spezzata: indicizzata, il resto pure", len(elementi) == 1)
es.controlla("il testo delle mail solo HTML è nell'indice", next(r["corpo"] for r in mail if "1.eml" in str(r["file_path"])) == "Attività segreta")
db = m.DatabaseManager(os.path.join(d, m.NOME_DB))


def cerca(parola):
    return db.conn.execute("SELECT COUNT(*) FROM emails WHERE trova(?, corpo)", (parola,)).fetchone()[0]


es.controlla("ricerca senza differenze di maiuscole e accenti", cerca("ATTIVITÀ") == cerca("attività") == cerca("attivita") == 1)
es.controlla("% e _ si cercano come caratteri normali", cerca("100%") == 1 and cerca("%") == 1 and cerca("_") == 0)
es.controlla("indice finito: non risulta interrotto", not db.incompleto() and not db.serve_indice_pim)
db.close()

interrotto = cartella_temp("interrotto")
scrivi_file(os.path.join(interrotto, "Inbox", "1.eml"), TESTA + "\r\nx")
db = m.DatabaseManager(os.path.join(interrotto, m.NOME_DB))
es.controlla("indicizzazione interrotta da un blocco: l'indice risulta da rifare", db.incompleto())
db.close()

rotto = cartella_temp("rotto")
scrivi_file(os.path.join(rotto, "1.eml"), TESTA + "\r\nx")
conn = sqlite3.connect(os.path.join(rotto, m.NOME_DB))
conn.execute("CREATE TABLE emails (id INTEGER)")
conn.commit()
conn.close()
finiti = []
lavoro = m.IndexerWorker(rotto, os.path.join(rotto, m.NOME_DB))
lavoro.finished.connect(lambda: finiti.append(1))
lavoro.run()
es.controlla(f"un errore dell'indice viene riferito e il lavoro finisce ({lavoro.errore})", finiti == [1] and lavoro.errore)

es.fine()
