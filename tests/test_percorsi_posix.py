"""Linux e macOS: nomi di file con «\\» (validi su POSIX) e indici vecchi con percorsi assoluti di un altro PC."""
import os
import sqlite3
from _comune import carica, cartella_temp, Esito, salta

if os.name == "nt":
    salta("su Windows «\\» non può stare in un nome di file")
m = carica()
radice = cartella_temp("posix")
EML = ("From: a@example.com\nTo: b@example.com\nSubject: {s}\nDate: Tue, 01 Dec 2026 10:00:00 +0100\n"
       "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\n\nciao\n")
FILE = {("Inbox", "fattura 1\\2.eml"): "fattura", ("Inbox", "Clienti\\Rossi", "dentro.eml"): "dentro",
        ("Sent", "C:\\strano.eml"): "strano"}
for parti, oggetto in FILE.items():
    p = os.path.join(radice, *parti)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(EML.format(s=oggetto))

esito = Esito()
db = os.path.join(radice, m.NOME_DB)
m.DatabaseManager(db).close()
m.IndexerWorker(radice, db).run()
c = sqlite3.connect(db)
righe = c.execute("SELECT oggetto, file_path FROM emails ORDER BY oggetto").fetchall()
esito.controlla(f"indicizzate tutte e 3 le mail ({[r[0] for r in righe]})", sorted(r[0] for r in righe) == sorted(FILE.values()))
for oggetto, fp in righe:
    esito.controlla(f"«{oggetto}» ritrovata dal percorso salvato {fp!r}", os.path.isfile(m.risolvi_percorso_eml(radice, fp)))

# indice «vecchio»: percorsi assoluti di un altro computer (cartella poi spostata)
c.execute("DELETE FROM emails")
for vecchio in ("/Users/utente/Posta/Inbox/fattura 1\\2.eml", "/Users/utente/Posta/Inbox/Clienti\\Rossi/dentro.eml",
                "/Users/utente/Posta/Sent/C:\\strano.eml"):
    c.execute("INSERT INTO emails (cartella, oggetto, file_path) VALUES ('x', ?, ?)", (os.path.basename(vecchio), vecchio))
c.commit()
c.close()
m.DatabaseManager(db).close()
c = sqlite3.connect(db)
for (fp,) in c.execute("SELECT file_path FROM emails"):
    esito.controlla(f"percorso vecchio {fp!r} ritrovato nella cartella spostata", os.path.isfile(m.risolvi_percorso_eml(radice, fp)))
c.close()
esito.fine()
