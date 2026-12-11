"""Particolarità di macOS: nomi lunghi multibyte, file AppleDouble «._», __MACOSX, .Trashes, cartelle in forma NFD."""
import os
import sqlite3
import zipfile
import unicodedata
from _comune import carica, cartella_temp, Esito

m = carica()
base = cartella_temp("macos")
EML = ("From: a@example.com\nTo: b@example.com\nSubject: {s}\nDate: Tue, 01 Dec 2026 10:00:00 +0100\n"
       "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\n\nciao\n")
APPLEDOUBLE = b"\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X        " + b"\x00" * 200
esito = Esito()


def scrivi(percorso, dati):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, "wb" if isinstance(dati, bytes) else "w", **({} if isinstance(dati, bytes) else {"encoding": "utf-8"})) as f:
        f.write(dati)


# 1) nomi lunghi con caratteri multibyte (APFS ed ext4: 255 byte per nome)
d = os.path.join(base, "nomi")
os.makedirs(d)
for etichetta, testo in [("accenti", "à" * 150), ("emoji", "📎" * 150), ("cinese", "邮件" * 60)]:
    nome = m.nome_windows_sicuro(testo + ".pdf", 150, "allegato")
    try:
        open(os.path.join(d, nome), "wb").close()
        creato = True
    except OSError:
        creato = False
    esito.controlla(f"nome lungo ({etichetta}): {len(nome.encode())} byte, file creato", creato and len(nome.encode()) <= 255)

# 2) AppleDouble e cartelle di sistema; 3) la stessa cartella in NFD e NFC
p = os.path.join(base, "posta")
scrivi(os.path.join(p, "Inbox", "vera.eml"), EML.format(s="vera"))
scrivi(os.path.join(p, "Inbox", "._vera.eml"), APPLEDOUBLE)
scrivi(os.path.join(p, "__MACOSX", "Inbox", "._vera.eml"), APPLEDOUBLE)
scrivi(os.path.join(p, ".Trashes", "cestinata.eml"), EML.format(s="cestino di sistema"))
scrivi(os.path.join(p, unicodedata.normalize("NFD", "Attività"), "a.eml"), EML.format(s="nfd"))
scrivi(os.path.join(p, "Attività", "b.eml"), EML.format(s="nfc"))
db = os.path.join(p, m.NOME_DB)
m.DatabaseManager(db).close()
m.IndexerWorker(p, db).run()
c = sqlite3.connect(db)
righe = c.execute("SELECT cartella, oggetto, file_path FROM emails").fetchall()
spazzatura = [r for r in righe if os.path.basename(r[2]).startswith("._") or "__MACOSX" in r[2] or ".Trashes" in r[2]]
esito.controlla("AppleDouble, __MACOSX e .Trashes non indicizzati", not spazzatura)
cartelle = {r[0] for r in righe if r[1] in ("nfd", "nfc")}
esito.controlla(f"NFD e NFC: una sola cartella «Attività» ({[ascii(x) for x in cartelle]})", len(cartelle) == 1)
trovate = c.execute("SELECT COUNT(*) FROM emails WHERE cartella LIKE ?", ("%Attività%",)).fetchone()[0]
esito.controlla(f"ricerca «Attività» scritta da tastiera: {trovate} mail su 2", trovate == 2)

# 4) indice vecchio con cartelle NFD: sistemato all'apertura
c.execute("UPDATE emails SET cartella = ? WHERE oggetto = 'nfc'", (unicodedata.normalize("NFD", "Attività"),))
c.commit()
c.close()
m.DatabaseManager(db).close()
c = sqlite3.connect(db)
n = c.execute("SELECT COUNT(DISTINCT cartella) FROM emails WHERE oggetto IN ('nfd','nfc')").fetchone()[0]
c.close()
esito.controlla("indice vecchio con cartelle NFD sistemato all'apertura", n == 1)

# 5) zip creato con il Finder (Comprimi): __MACOSX/._* e .DS_Store non vanno estratti
z = os.path.join(base, "finder.zip")
with zipfile.ZipFile(z, "w") as zf:
    zf.writestr("Posta/Inbox/vera.eml", EML.format(s="vera"))
    zf.writestr("__MACOSX/Posta/Inbox/._vera.eml", APPLEDOUBLE)
    zf.writestr("Posta/.DS_Store", b"\x00\x00\x00\x01Bud1")
dest = os.path.join(base, "estratto")
m.estrai_archivio(z, dest)
estratti = [os.path.relpath(os.path.join(r, f), dest) for r, _d, fs in os.walk(dest) for f in fs]
esito.controlla(f"zip del Finder: estratti solo i file veri ({estratti})",
                any(x.endswith("vera.eml") for x in estratti)
                and not any("__MACOSX" in x or os.path.basename(x).startswith("._") or x.endswith(".DS_Store") for x in estratti))
esito.fine()
