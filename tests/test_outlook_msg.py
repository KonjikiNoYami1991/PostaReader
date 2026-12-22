"""Mail ed elementi di Outlook (.msg) creati da tests/_msg.py: destinatari, allegati, immagini incorporate, mail
allegate, appuntamenti, attività e contatti. I .pst/.ost non hanno una prova: vedi la nota in fondo."""
import os
import io
import email
from email import policy
from datetime import datetime, timezone
import olefile
from _comune import carica, cartella_temp, scrivi_file, indicizza, fuso_locale, Esito
from _msg import crea_msg, oggetto_msg

fuso_locale("Europe/Rome")
m = carica()
es = Esito()
base = cartella_temp("msg")
origine = os.path.join(base, "origine")
UTC = timezone.utc
QUANDO = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
GRANDE = bytes(range(256)) * 40                            # oltre 4096 byte: settori normali, non «mini stream»
PNG = b"\x89PNG\r\n\x1a\nfinto"


def locale(*utc):
    return datetime(*utc, tzinfo=UTC).astimezone().strftime("%Y-%m-%d %H:%M")


# ---------- mail ----------
interna = oggetto_msg({0x001A: "IPM.Note", 0x0037: "Mail dentro", 0x1000: "testo interno"}, annidato=True)
dati = crea_msg(
    {0x001A: "IPM.Note", 0x0037: "Perché no? €", 0x0C1A: "Anna Prova", 0x5D01: "anna@prova.example", 0x0039: QUANDO,
     0x1000: "ciao dalla città", 0x1013: b'<html><meta charset="utf-8"><p>citt\xc3\xa0<img src="cid:logo1"></p></html>',
     0x1035: "<1@prova.example>"},
    destinatari=[(1, "Luca", "luca@prova.example"), (2, "Sara", "sara@prova.example")],
    allegati=[{0x3707: "relazione finale.bin", 0x3701: GRANDE},
              {0x3707: "logo.png", 0x3701: PNG, 0x370E: "image/png", 0x3712: "logo1"},
              ({0x3707: "Mail dentro"}, interna)])
with olefile.OleFileIO(io.BytesIO(dati), raise_defects=olefile.DEFECT_UNSURE) as ole:
    es.controlla("il .msg fittizio è un contenitore OLE valido per olefile, senza anomalie",
                 not ole.parsing_issues and ole.openstream("__attach_version1.0_#00000000/__substg1.0_37010102").read() == GRANDE)
p = scrivi_file(os.path.join(origine, "Clienti", "mail.msg"), dati)
es.controlla("mail.msg riconosciuta", m.rileva_sorgente(p)[0] == "msg" and m.msg_pim(p) is None)
eml = email.message_from_bytes(m.msg_in_eml(p), policy=policy.default)
es.controlla(f"[mail] oggetto «{eml['Subject']}»", eml["Subject"] == "Perché no? €")
es.controlla("[mail] mittente, A, Cc", (eml["From"], eml["To"], eml["Cc"]) ==
             ("Anna Prova <anna@prova.example>", "Luca <luca@prova.example>", "Sara <sara@prova.example>"))
es.controlla("[mail] data", eml["Date"].datetime == QUANDO)
es.controlla("[mail] testo e HTML", "ciao dalla città" in eml.get_body(("plain",)).get_content() and
             "<p>città" in eml.get_body(("html",)).get_content())
allegati = {n: part for n, part in m.allegati_da_msg(eml)}
es.controlla(f"[mail] allegati {sorted(allegati)}: l'immagine incorporata non compare",
             sorted(allegati) == ["Mail dentro.eml", "relazione finale.bin"])
es.controlla("[mail] allegato grande identico", "relazione finale.bin" in allegati and
             m.payload_allegato(allegati["relazione finale.bin"]) == GRANDE)
es.controlla("[mail] mail allegata leggibile", "Mail dentro.eml" in allegati and
             b"Subject: Mail dentro" in m.payload_allegato(allegati["Mail dentro.eml"]))

# ---------- appuntamento, attività, contatto ----------
scrivi_file(os.path.join(origine, "Agenda", "riunione.msg"), crea_msg(
    {0x001A: "IPM.Appointment", 0x0037: "Riunione, budget", 0x1000: "riga uno\nriga due"},
    nominate={0x820D: QUANDO, 0x820E: datetime(2026, 12, 1, 10, 30, tzinfo=UTC), 0x8208: "Sala A"}))
scrivi_file(os.path.join(origine, "Agenda", "attivita.msg"), crea_msg(
    {0x001A: "IPM.Task", 0x0037: "Pagare F24"}, nominate={0x8105: datetime(2026, 12, 16, 11, 0, tzinfo=UTC), 0x811C: True}))
scrivi_file(os.path.join(origine, "Rubrica", "contatto.msg"), crea_msg(
    {0x001A: "IPM.Contact", 0x3001: "Niccolò Prova", 0x3A06: "Niccolò", 0x3A11: "Prova", 0x3A1C: "0000001",
     0x3A16: "Ditta; Figli"}, nominate={0x8083: "nic@prova.example"}))

dest = os.path.join(base, "dest")
ok, info = m.importa_posta(origine, dest)
posta, elementi = indicizza(m, dest)
es.controlla(f"cartella di .msg importata ({info})", ok and not info["errori"] and (info["convertite"], info["elementi"]) == (1, 3))
es.controlla("[indice] mail nella sua cartella", [(r["cartella"], r["oggetto"]) for r in posta] ==
             [("Clienti", "Perché no? €")])
per_tipo = {r["tipo"]: r for r in elementi}
r = per_tipo.get("evento", {})
es.controlla(f"[indice] appuntamento {[r.get(k) for k in ('titolo', 'inizio', 'fine', 'luogo')]}",
             [r.get(k) for k in ("titolo", "inizio", "fine", "luogo")] ==
             ["Riunione, budget", locale(2026, 12, 1, 9, 0), locale(2026, 12, 1, 10, 30), "Sala A"])
r = per_tipo.get("attivita", {})
es.controlla(f"[indice] attività completata {[r.get(k) for k in ('titolo', 'inizio', 'extra')]}",
             [r.get(k) for k in ("titolo", "inizio", "extra")] == ["Pagare F24", locale(2026, 12, 16, 11, 0), "completata"])
r = per_tipo.get("contatto", {})
es.controlla(f"[indice] contatto {[r.get(k) for k in ('titolo', 'persone', 'luogo')]}",
             [r.get(k) for k in ("titolo", "persone", "luogo")] == ["Niccolò Prova", "nic@prova.example, 0000001", "Ditta; Figli"])

rovinato = scrivi_file(os.path.join(base, "rovinati", "rotto.msg"), dati[:1500])
scrivi_file(os.path.join(base, "rovinati", "buono.msg"), dati)
ok, info = m.importa_posta(os.path.dirname(rovinato), os.path.join(base, "dest-rovinati"))
es.controlla(f"un .msg troncato è segnalato e non ferma gli altri ({info})",
             ok and info["convertite"] == 1 and len(info["errori"]) == 1 and "rotto.msg" in info["errori"][0])
es.fine()

# .pst/.ost: non esiste una libreria libera che li scriva (libpff li legge soltanto) e un file preso da altri potrebbe
# contenere dati veri, quindi qui non c'è una prova. Serve un .pst creato apposta con Outlook e dati inventati.
