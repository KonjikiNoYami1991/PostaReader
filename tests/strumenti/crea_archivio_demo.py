"""Archivio dimostrativo (persone, aziende e indirizzi inventati) per gli screenshot del README.

Uso:  python tests/strumenti/crea_archivio_demo.py CARTELLA
Crea mail .eml (Inbox, Sent, Lavoro), un calendario .ics e una rubrica .vcf. Domini .example: nessun indirizzo reale.
"""
import os, sys, email.utils, datetime as dt
from email.message import EmailMessage


def pdf_minimo(testo="Documento dimostrativo"):
    """PDF di una pagina con una riga di testo, scritto a mano (nessuna libreria)."""
    flusso = f"BT /F1 18 Tf 72 770 Td ({testo}) Tj ET".encode("latin-1")
    oggetti = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
               b"/Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length %d >>\nstream\n" % len(flusso) + flusso + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, posizioni = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(oggetti, 1):
        posizioni.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(oggetti) + 1)
    out += b"".join(b"%010d 00000 n \n" % p for p in posizioni)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(oggetti) + 1, xref)
    return bytes(out)


if len(sys.argv) != 2:
    sys.exit(__doc__)
dest = sys.argv[1]
os.makedirs(dest, exist_ok=True)
os.chdir(dest)
pdf = pdf_minimo()
tz = dt.timezone(dt.timedelta(hours=1))
D = lambda *a: dt.datetime(*a, tzinfo=tz)
mails = [
    ("Inbox", "Studio Bianchi <segreteria@studiobianchi.example>", "Verbale della riunione del 3 dicembre", D(2026, 12, 4, 9, 12),
     "<p>Buongiorno Anna,</p><p>in allegato il <b>verbale della riunione</b> del 3 dicembre, con le decisioni sul nuovo archivio documentale:</p>"
     "<ul><li>migrazione della posta entro gennaio</li><li>conservazione dei documenti firmati</li><li>formazione del personale</li></ul>"
     "<p>Cordiali saluti,<br>Laura Bianchi<br><i>Studio Bianchi</i></p>"
     # logo remoto: nell'anteprima resta bloccato e compare la barra dei contenuti esterni
     "<p><img src='https://studiobianchi.example/logo.png' width='1' height='1' alt=''></p>", "Verbale 2026-12-03.pdf"),
    ("Inbox", "Comune di Valfiorita <protocollo@comune-valfiorita.example>", "Conferma di ricezione della pratica n. 2026/418", D(2026, 12, 3, 16, 40),
     "<p>Gentile utente,</p><p>la pratica <b>n. 2026/418</b> è stata protocollata. Riceverà le comunicazioni successive a questo indirizzo.</p><p>Ufficio Protocollo</p>", None),
    ("Inbox", "Marco Esposito <marco.esposito@example.it>", "Foto della gita al lago", D(2026, 12, 1, 20, 5),
     "<p>Ciao! Ecco il link all'album della gita di domenica. Ci vediamo sabato?</p><p>Marco</p>", None),
    ("Inbox", "Fornitore Energia <fatture@energia-demo.example>", "Fattura di novembre 2026", D(2026, 11, 28, 8, 30),
     "<p>Gentile cliente, è disponibile la fattura di novembre. Importo: <b>84,20 €</b>, scadenza 15/12/2026.</p>", "Fattura 2026-11.pdf"),
    ("Inbox", "Giulia Romano <giulia.romano@example.it>", "Re: Proposta per il convegno di primavera", D(2026, 11, 26, 11, 47),
     "<p>Perfetto, allora confermo la sala per il 14 marzo.</p><p>Giulia</p><hr><p><b>Da:</b> Anna Verdi<br><b>Inviato:</b> 25 novembre 2026<br>"
     "<b>Oggetto:</b> Proposta per il convegno di primavera</p><p>Ciao Giulia, ti propongo il 14 marzo...</p>", None),
    ("Sent", "Anna Verdi <anna.verdi@example.it>", "Proposta per il convegno di primavera", D(2026, 11, 25, 18, 2),
     "<p>Ciao Giulia, ti propongo il 14 marzo per il convegno: la sala grande è libera.</p><p>Anna</p>", None),
    ("Lavoro", "Ufficio Personale <personale@azienda-demo.example>", "Calendario delle ferie 2027", D(2026, 11, 20, 10, 0),
     "<p>Si invita a indicare i periodi di ferie del 2027 entro il 31 dicembre.</p>", "Modulo ferie 2027.pdf"),
    ("Lavoro", "Paolo Ferri <paolo.ferri@azienda-demo.example>", "Report trimestrale", D(2026, 10, 2, 14, 25),
     "<p>Ciao Anna, ti mando il report del terzo trimestre. Fammi sapere se servono correzioni.</p>", "Report Q3 2026.pdf"),
]
for i, (cart, frm, sub, d, html, allegato) in enumerate(mails):
    os.makedirs(cart, exist_ok=True)
    m = EmailMessage()
    m["From"] = frm
    m["To"] = "Giulia Romano <giulia.romano@example.it>" if cart == "Sent" else "Anna Verdi <anna.verdi@example.it>"
    m["Subject"] = sub
    m["Date"] = email.utils.format_datetime(d)
    m["Message-ID"] = f"<demo{i}@example.it>"
    m.set_content("Versione testo.")
    m.add_alternative(f"<html><body style='font-family:sans-serif'>{html}</body></html>", subtype="html")
    if allegato:
        m.add_attachment(pdf, maintype="application", subtype="pdf", filename=allegato)
    open(f"{cart}/{i:02d}.eml", "wb").write(bytes(m))

ics = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Demo//IT\r\n"
eventi = [("20261214T100000", "20261214T113000", "Riunione di progetto", "Sala riunioni 2", "FREQ=WEEKLY;BYDAY=MO"),
          ("20261218T090000", "20261218T100000", "Consegna del report annuale", "Ufficio", None),
          ("20261222", "20261223", "Cena di Natale dello studio", "Trattoria del Borgo", None),
          ("20270314T090000", "20270314T180000", "Convegno di primavera", "Centro congressi", None)]
for i, (a, b, t, luogo, r) in enumerate(eventi):
    p = ";VALUE=DATE" if len(a) == 8 else ";TZID=Europe/Rome"
    ics += (f"BEGIN:VEVENT\r\nUID:demo{i}@example.it\r\nDTSTAMP:20261201T100000Z\r\nDTSTART{p}:{a}\r\nDTEND{p}:{b}\r\n"
            f"SUMMARY:{t}\r\nLOCATION:{luogo}\r\n" + (f"RRULE:{r}\r\n" if r else "") + "END:VEVENT\r\n")
ics += "END:VCALENDAR\r\n"
open("calendario.ics", "w", newline="").write(ics)

vcf = ""
for n, c, e, tel, org in [("Bianchi", "Laura", "laura@studiobianchi.example", "+39 02 0000 0001", "Studio Bianchi"),
                          ("Esposito", "Marco", "marco.esposito@example.it", "+39 333 000 0002", ""),
                          ("Romano", "Giulia", "giulia.romano@example.it", "+39 06 0000 0003", "Associazione Convegni"),
                          ("Ferri", "Paolo", "paolo.ferri@azienda-demo.example", "+39 011 000 0004", "Azienda Demo")]:
    vcf += (f"BEGIN:VCARD\r\nVERSION:3.0\r\nN:{n};{c};;;\r\nFN:{c} {n}\r\nEMAIL:{e}\r\nTEL:{tel}\r\n"
            + (f"ORG:{org}\r\n" if org else "") + "END:VCARD\r\n")
open("rubrica.vcf", "w", newline="").write(vcf)
print(f"Archivio dimostrativo creato in {os.getcwd()}")
