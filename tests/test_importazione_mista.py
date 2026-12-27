"""Archivi e cartelle con formati diversi insieme, nomi che diventano uguali, rubriche CSV italiane e giorni interi di Outlook."""
import os
import zipfile
from datetime import datetime, timedelta, timezone

from _comune import Esito, carica, cartella_temp, indicizza, scrivi_file
from _msg import crea_msg

m = carica()
es = Esito()
UTC = timezone.utc


def mail(oggetto):
    return f"From: a@prova.example\nTo: b@prova.example\nSubject: {oggetto}\nDate: Tue, 01 Dec 2026 10:00:00 +0100\n\nciao\n"


def oggetti(cartella):
    return sorted(r["oggetto"] for r in indicizza(m, cartella)[0])


mbox = "".join(f"From a@prova.example Tue Dec 01 10:00:00 2026\n{mail(o)}\n" for o in ("M1", "M2"))
msg = crea_msg({0x001A: "IPM.Note", 0x0037: "Da Outlook", 0x1000: "ciao"})

# ---------- .eml insieme ad altri formati ----------
d = cartella_temp("misto")
archivio = os.path.join(d, "misto.zip")
with zipfile.ZipFile(archivio, "w") as z:
    z.writestr("Clienti/1.eml", mail("E1"))
    z.writestr("Vecchia/posta.mbox", mbox)
    z.writestr("Vecchia/uno.msg", msg)
    z.writestr("Vecchia/rotto.msg", b"non e' un file di Outlook")
    z.writestr("Briefcase/modulo.msg", msg)                     # file della Valigetta: resta un file
    z.writestr("Briefcase/modulo.msg.meta", "{}")
ok, info = m.importa_posta(archivio, os.path.join(d, "zip"))
es.controlla(f"zip misto: tutte le mail {oggetti(os.path.join(d, 'zip'))}", ok and oggetti(os.path.join(d, "zip")) == ["Da Outlook", "E1", "M1", "M2"])
es.controlla(f"zip misto: il file non convertito è segnalato e non cancellato {info['errori']}",
             len(info["errori"]) == 1 and os.path.exists(os.path.join(d, "zip", "Vecchia", "rotto.msg")))
es.controlla("zip misto: i file della Valigetta non si toccano", os.path.exists(os.path.join(d, "zip", "Briefcase", "modulo.msg")))

origine = os.path.join(d, "cartella")
scrivi_file(os.path.join(origine, "0.eml"), mail("E0"))
scrivi_file(os.path.join(origine, "Clienti", "1.eml"), mail("E1"))
scrivi_file(os.path.join(origine, "posta.mbox"), mbox)
tipo, descrizione = m.rileva_sorgente(origine)
es.controlla(f"cartella mista: da convertire ({descrizione})", tipo == "cartella_da_convertire")
ok, info = m.importa_posta(origine, os.path.join(origine, "Posta pronta"))      # destinazione dentro l'origine
es.controlla(f"cartella mista: tutte le mail, una volta sola {info}", oggetti(os.path.join(origine, "Posta pronta")) == ["E0", "E1", "M1", "M2"])
es.controlla("cartella mista: gli originali restano", all(os.path.exists(os.path.join(origine, x)) for x in ("0.eml", "posta.mbox")))
es.controlla("una cartella già pronta si apre com'è", m.rileva_sorgente(os.path.join(origine, "Posta pronta"))[0] == "cartella_eml")

# ---------- nomi che diventano uguali ----------
lungo = "R" * 130
archivio = os.path.join(d, "doppi.zip")
with zipfile.ZipFile(archivio, "w") as z:
    for i, n in enumerate(("Offerta: gennaio.eml", "Offerta? gennaio.eml", lungo + "1.eml", lungo + "2.eml")):
        z.writestr("Inbox/" + n, mail(f"D{i}"))
        z.writestr(f"Inbox/{n}.meta", f"meta {i}")
m.estrai_archivio(archivio, os.path.join(d, "doppi"))
es.controlla(f"nomi uguali dopo la pulizia: nessuna mail persa {oggetti(os.path.join(d, 'doppi'))}",
             oggetti(os.path.join(d, "doppi")) == ["D0", "D1", "D2", "D3"])
coppie = []
for nome in os.listdir(os.path.join(d, "doppi", "Inbox")):
    if nome.endswith(".eml"):
        with open(os.path.join(d, "doppi", "Inbox", nome)) as f, open(os.path.join(d, "doppi", "Inbox", nome + ".meta")) as g:
            coppie.append(f"D{g.read()[-1]}" in f.read())
es.controlla("ogni .meta resta accanto al suo file", coppie == [True] * 4)

# ---------- rubrica CSV ----------
for colonna in ("Indirizzo posta elettronica", "E-mail"):
    r = m.elementi_csv_contatti(f"Nome,Cognome,Società,Telefono cellulare,{colonna}\nLuca,Prova,Ditta,0001,luca@prova.example\n")
    es.controlla(f"rubrica italiana con «{colonna}»: nome, cognome e società",
                 len(r) == 1 and r[0]["titolo"] == "Luca Prova" and ("Azienda", "Ditta") in r[0]["campi"])
r = m.elementi_csv_contatti("Name,Given Name,Family Name,E-mail 1 - Value\nLuca Prova,Luca,Prova,luca@prova.example\n")
es.controlla("rubrica di Google: il nome completo non si ripete", [x["titolo"] for x in r] == ["Luca Prova"])

# ---------- Outlook: giorni interi, scadenze, a capo ----------
for fuso in (-8, 0, 1, 9):                                      # mezzanotte locale di chi ha creato l'evento
    zona = timezone(timedelta(hours=fuso))
    percorso = scrivi_file(os.path.join(d, f"ferie{fuso}.msg"), crea_msg(
        {0x001A: "IPM.Appointment", 0x0037: "Ferie", 0x1000: "riga1\r\nriga2\r\nriga3"},
        nominate={0x820D: datetime(2026, 12, 24, tzinfo=zona).astimezone(UTC),
                  0x820E: datetime(2026, 12, 26, tzinfo=zona).astimezone(UTC), 0x8215: True}))
    e = m.elementi_ics(m.msg_pim(percorso)[1])[0]
    es.controlla(f"evento di due giorni interi, fuso {fuso:+d}: {e['inizio']} - {e['fine']}",
                 (e["inizio"], e["fine"]) == ("2026-12-24", "2026-12-25"))
es.controlla("descrizione Outlook con a capo di Windows: intera", e["descrizione"] == "riga1\nriga2\nriga3")
e = m.elementi_vcf(m.vcf_da_campi("Luca Prova", note="riga1\r\nriga2"))[0]
es.controlla("nota di un contatto Outlook: intera", e["descrizione"] == "riga1\nriga2")
inizio = datetime(2026, 12, 24).astimezone().astimezone(UTC)     # .pst: la proprietà «giorno intero» non si può leggere
e = m.elementi_ics(m.pim_outlook("evento", {}, {0x0060: inizio, 0x0061: inizio + timedelta(days=1)}, {}, "Ferie", "")[1])[0]
es.controlla(f"evento da .pst da mezzanotte a mezzanotte: giorno intero ({e['inizio']})", e["inizio"] == "2026-12-24")
e = m.elementi_ics(m.pim_outlook("evento", {}, {0x0060: inizio + timedelta(hours=9), 0x0061: inizio + timedelta(hours=10)}, {},
                                 "Riunione", "")[1])[0]
es.controlla(f"evento da .pst con orario: resta con l'orario ({e['inizio']})", e["inizio"] == "2026-12-24 09:00")

es.fine()
