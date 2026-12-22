"""Esportazione di calendario, attività e contatti in .ics, .vcf e .csv (esporta_elementi): quello che si salva
deve potersi rileggere uguale."""
import os
import csv
import sqlite3
from datetime import datetime, timezone
from _comune import carica, cartella_temp, fuso_locale, Esito

FUSO_FISSATO = fuso_locale("Europe/Rome")
m = carica()
es = Esito()
base = cartella_temp("esporta")


def esporta(elementi, nome):
    p = os.path.join(base, nome)
    m.esporta_elementi(elementi, p)
    with open(p, "rb") as f:
        return f.read()


def nucleo(e):
    return {k: v for k, v in e.items() if k not in ("raw", "cartella")}


# ---------- .ics: elementi letti da un .ics ----------
ICS = "\r\n".join([
    "BEGIN:VCALENDAR", "VERSION:2.0", "BEGIN:VTIMEZONE", "TZID:Ufficio", "BEGIN:STANDARD", "DTSTART:19701025T030000",
    "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "END:STANDARD", "END:VTIMEZONE",
    "BEGIN:VEVENT", "UID:1@prova.example", "SUMMARY:Riunione\\, città", "DTSTART;TZID=Europe/Rome:20261201T100000",
    "DTEND;TZID=Europe/Rome:20261201T110000", "RRULE:FREQ=WEEKLY;COUNT=4", "EXDATE;TZID=Europe/Rome:20261208T100000",
    "DESCRIPTION:uno\\ndue", "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-PT15M", "END:VALARM", "END:VEVENT",
    "BEGIN:VEVENT", "UID:2@prova.example", "SUMMARY:Ferie", "DTSTART;VALUE=DATE:20261224", "DTEND;VALUE=DATE:20261227", "END:VEVENT",
    "BEGIN:VTODO", "UID:3@prova.example", "SUMMARY:Pagare", "DUE:20261216T110000Z", "STATUS:COMPLETED", "END:VTODO",
    "BEGIN:VEVENT", "UID:4@prova.example", "SUMMARY:Fuso del file", "DTSTART;TZID=Ufficio:20261201T100000", "END:VEVENT",
    "END:VCALENDAR", ""])
originali = m.elementi_ics(ICS)
testo = esporta(originali, "calendario.ics").decode("utf-8")
riletti = m.elementi_ics(testo)
es.controlla(f"[ics] {len(riletti)} elementi riletti identici", len(riletti) == 4 and
             [nucleo(e) for e in riletti] == [nucleo(e) for e in originali])
es.controlla("[ics] un solo calendario, a capo CRLF", testo.count("BEGIN:VCALENDAR") == testo.count("END:VCALENDAR") == 1 and
             "\n" not in testo.replace("\r\n", "") and testo.endswith("END:VCALENDAR\r\n"))
es.controlla("[ics] eccezioni e avvisi conservati", "EXDATE;TZID=Europe/Rome:20261208T100000" in testo and "TRIGGER:-PT15M" in testo)
es.controlla("[ics] le definizioni VTIMEZONE dei fusi usati (TZID=Ufficio) finiscono nel file esportato",
             testo.count("BEGIN:VTIMEZONE") == 1 and testo.index("END:VTIMEZONE") < testo.index("BEGIN:VEVENT"))

# ---------- .ics: elementi senza testo originale (Google Tasks, rubrica e calendario di Thunderbird, metadati Zimbra) ----------
quando = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
evento = m.nuovo_elemento("evento", "Visita; controllo", inizio=m._fmt(quando), luogo="Via Finta, 1", descrizione="a\nb")
giornata = m.nuovo_elemento("evento", "Festa", inizio="2026-12-25", fine="2026-12-25", tutto_giorno=True)
fatta = m.nuovo_elemento("attivita", "Fatta", inizio="2026-12-10", campi=[("Stato", "completata")])
testo = esporta([evento, giornata, fatta], "ricreati.ics").decode("utf-8")
riletti = m.elementi_ics(testo)
es.controlla("[ics ricreato] titoli, luogo e descrizione", [(e["tipo"], e["titolo"]) for e in riletti] ==
             [("evento", "Visita; controllo"), ("evento", "Festa"), ("attivita", "Fatta")] and
             (riletti[0]["luogo"], riletti[0]["descrizione"]) == ("Via Finta, 1", "a\nb"))
if FUSO_FISSATO:                      # in UTC (i computer di GitHub) lo spostamento non si vedrebbe
    es.controlla(f"[ics ricreato] stessa ora dopo l'esportazione ({evento['inizio']} / {riletti[0]['inizio']})",
                 riletti[0]["inizio"] == evento["inizio"])
es.controlla(f"[ics ricreato] evento a giorno intero ancora a giorno intero (riletto {riletti[1]['inizio']})",
             riletti[1]["tutto_giorno"] and riletti[1]["inizio"] == riletti[1]["fine"] == "2026-12-25")
es.controlla("[ics ricreato] attività completata ancora completata", dict(riletti[2]["campi"]).get("Stato") == "completata")

# calendario locale di Thunderbird: la fine dei giorni interi è esclusa, come in DTEND
tb = os.path.join(base, "local.sqlite")
c = sqlite3.connect(tb)
c.execute("CREATE TABLE cal_events (id TEXT, title TEXT, event_start INTEGER, event_end INTEGER, flags INTEGER)")
micro = lambda *d: int(datetime(*d, tzinfo=timezone.utc).timestamp() * 1e6)
c.execute("INSERT INTO cal_events VALUES ('1', 'Ferie', ?, ?, 8)", (micro(2026, 12, 24), micro(2026, 12, 27)))
c.commit()
c.close()
ferie = m.elementi_sqlite_thunderbird(tb)
riletti = m.elementi_ics(esporta(ferie, "thunderbird.ics"))
es.controlla(f"[ics ricreato] giorni interi di Thunderbird dal 24 al 26 ({ferie[0]['inizio']} / {ferie[0]['fine']})",
             [(e["inizio"], e["fine"]) for e in ferie + riletti] == [("2026-12-24", "2026-12-26")] * 2)

# ---------- .vcf ----------
VCF = "\r\n".join(["BEGIN:VCARD", "VERSION:3.0", "FN:Zoë Prova", "EMAIL;TYPE=WORK:zoe@prova.example", "TEL;TYPE=CELL:0000001",
                   "BDAY:1980-05-17", "X-PERSONALE:resta", "PHOTO;ENCODING=b;TYPE=JPEG:/9j/4AAQ", " SkZJRg==", "END:VCARD", ""])
originali = m.elementi_vcf(VCF)
testo = esporta(originali * 2, "contatti.vcf").decode("utf-8")
riletti = m.elementi_vcf(testo)
es.controlla("[vcf] schede rilette identiche, campi personali e foto compresi", len(riletti) == 2 and
             nucleo(riletti[1]) == nucleo(originali[0]) and "X-PERSONALE:resta" in testo)
da_csv = m.elementi_csv_contatti("Name,E-mail,Phone,Company,Notes\nLuca Prova,luca@prova.example,0000002,\"Ditta, Figli\",nota\n")
riletto = m.elementi_vcf(esporta(da_csv, "da_csv.vcf"))[0]
es.controlla("[vcf] contatto da .csv: nome, email, telefono, azienda, nota",
             [riletto["titolo"], riletto["persone"], riletto["luogo"], riletto["descrizione"]] ==
             ["Luca Prova", "luca@prova.example, 0000002", "Ditta, Figli", "nota"])
zimbra = m._contatto_zimbra({"firstName": "Sara", "lastName": "Prova", "email": "sara@prova.example", "mobilePhone": "0000003",
                             "workPhone": "0000004", "homeCity": "Paese", "birthday": "1980-05-17"}, "Contatti")
testo = esporta([zimbra], "zimbra.vcf").decode("utf-8")
es.controlla("[vcf] contatto Zimbra/Carbonio: nome ed email", "FN:Sara Prova" in testo and "sara@prova.example" in testo)
es.controlla("[vcf] contatto Zimbra/Carbonio: cellulare e telefono di lavoro presenti nel .vcf",
             "0000003" in testo and "0000004" in testo)
es.controlla("[vcf] contatto Zimbra/Carbonio: indirizzo e compleanno presenti nel .vcf",
             "Paese" in testo and "1980" in testo)

# ---------- .csv ----------
grezzo = esporta(m.elementi_ics(ICS) + originali, "tutto.csv")
es.controlla("[csv] BOM UTF-8 per Excel", grezzo.startswith(b"\xef\xbb\xbf"))
righe = list(csv.reader(grezzo.decode("utf-8-sig").splitlines(keepends=True), delimiter=";"))
es.controlla(f"[csv] intestazione e {len(righe) - 1} righe da 9 colonne", len(righe) == 6 and {len(r) for r in righe} == {9})
es.controlla("[csv] accenti, tipi e a capo", righe[1][:2] == ["Calendario", "Riunione, città"] and
             righe[1][8].replace("\r\n", "\n") == "uno\ndue" and righe[5][:2] == ["Contatti", "Zoë Prova"])
es.controlla("[vuoto] nessun elemento: .ics valido e .vcf vuoto", esporta([], "v.ics").decode().split() ==
             ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//PostaReader//IT", "END:VCALENDAR"] and esporta([], "v.vcf") == b"")
es.fine()
