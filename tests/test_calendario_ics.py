"""Calendari .ics: fusi orari (UTC, IANA, nomi Windows, ora legale), giorni interi, ricorrenze, attività, inviti,
righe spezzate, e il percorso completo fino all'indice."""
import os
from datetime import datetime, timezone
from _comune import carica, cartella_temp, scrivi_file, indicizza, fuso_locale, Esito

fuso_locale("Europe/Rome")
m = carica()
es = Esito()


def ics(*righe, comp="VEVENT", testa=()):
    return "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", *testa, f"BEGIN:{comp}", "UID:1@prova.example", *righe,
                        f"END:{comp}", "END:VCALENDAR", ""])


def primo(*righe, **kw):
    return m.elementi_ics(ics(*righe, **kw))[0]


def locale(*utc):
    """Istante UTC scritto nell'ora di questo computer, come lo mostra il programma."""
    return datetime(*utc, tzinfo=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")


def campo(e, nome):
    return dict(e["campi"]).get(nome)


# ---------- fusi orari: (DTSTART, istante UTC atteso) ----------
FUSI = {
    "UTC": ("DTSTART:20261201T090000Z", (2026, 12, 1, 9, 0)),
    "Roma, ora solare": ("DTSTART;TZID=Europe/Rome:20261201T100000", (2026, 12, 1, 9, 0)),
    "Roma, ora legale": ("DTSTART;TZID=Europe/Rome:20260701T100000", (2026, 7, 1, 8, 0)),
    "Roma, giorno del cambio d'ora": ("DTSTART;TZID=Europe/Rome:20260329T100000", (2026, 3, 29, 8, 0)),
    "New York": ("DTSTART;TZID=America/New_York:20261201T100000", (2026, 12, 1, 15, 0)),
    "Buenos Aires (nome in tre parti)": ("DTSTART;TZID=America/Argentina/Buenos_Aires:20261201T100000", (2026, 12, 1, 13, 0)),
    "nome Windows tra virgolette": ('DTSTART;TZID="Eastern Standard Time":20261201T100000', (2026, 12, 1, 15, 0)),
    "cambio di data": ("DTSTART;TZID=Asia/Tokyo:20270101T030000", (2026, 12, 31, 18, 0)),
}
for nome, (riga, utc) in FUSI.items():
    e = primo("SUMMARY:x", riga)
    es.controlla(f"[fuso] {nome}: {e['inizio']} = {locale(*utc)}", e["inizio"] == locale(*utc))
e = primo("DTSTART;TZID=Fuso Inventato:20261201T100000")
es.controlla("[fuso] sconosciuto: resta l'ora scritta nel file", e["inizio"] == "2026-12-01 10:00")
es.controlla("[fuso] ora senza fuso: resta com'è", primo("DTSTART:20261201T100000")["inizio"] == "2026-12-01 10:00")
e = primo("DTSTART;TZID=/mozilla.org/20050126_1/America/New_York:20261201T100000")
es.controlla(f"[fuso] TZID con prefisso «/mozilla.org/…/America/New_York»: atteso {locale(2026, 12, 1, 15, 0)}, "
             f"letto {e['inizio']}", e["inizio"] == locale(2026, 12, 1, 15, 0))
e = primo("DTSTART;TZID=/prova.example/1/America/Argentina/Buenos_Aires:20261201T100000")
es.controlla("[fuso] prefisso e nome in tre parti", e["inizio"] == locale(2026, 12, 1, 13, 0))
non_validi = [w for w, z in m._TZ_WINDOWS.items() if not m._fuso_valido(z)]
es.controlla(f"[fuso] tutti i {len(m._TZ_WINDOWS)} nomi Windows portano a un fuso esistente {non_validi}",
             len(m._TZ_WINDOWS) > 130 and not non_validi)
e = primo('DTSTART;TZID="Tokyo Standard Time":20261201T100000')
es.controlla(f"[fuso] nome Windows «Tokyo Standard Time»: atteso {locale(2026, 12, 1, 1, 0)}, letto {e['inizio']}",
             e["inizio"] == locale(2026, 12, 1, 1, 0))

# ---------- durata e giorni interi ----------
e = primo("DTSTART:20261201T090000Z", "DURATION:PT1H30M")
es.controlla("[durata] DURATION al posto di DTEND", e["fine"] == locale(2026, 12, 1, 10, 30))
e = primo("DTSTART;VALUE=DATE:20261224", "DTEND;VALUE=DATE:20261227")
es.controlla(f"[giorni interi] dal 24 al 26, fine esclusa ({e['inizio']} / {e['fine']})",
             e["tutto_giorno"] and (e["inizio"], e["fine"]) == ("2026-12-24", "2026-12-26"))
e = primo("DTSTART;VALUE=DATE:20261225", "DTEND;VALUE=DATE:20261226")
es.controlla("[giorni interi] un giorno solo", (e["inizio"], e["fine"]) == ("2026-12-25", "2026-12-25"))

# ---------- ricorrenze ----------
RICORRENZE = {
    "FREQ=DAILY;COUNT=10": "ogni giorno · 10 volte",
    "FREQ=WEEKLY;BYDAY=MO,WE,FR": "ogni settimana · lun, mer, ven",
    "FREQ=WEEKLY;INTERVAL=2;BYDAY=TU": "ogni settimana (ogni 2) · mar",
    "FREQ=MONTHLY;UNTIL=20271231": "ogni mese · fino al 2027-12-31",
    "FREQ=MONTHLY;BYDAY=TU;BYSETPOS=2": "ogni mese · il 2º mar",
    "FREQ=MONTHLY;BYDAY=-1FR": "ogni mese · l'ultimo ven",
    "FREQ=YEARLY;BYDAY=1SU,-1SU": "ogni anno · la 1ª dom, l'ultima dom",
    "FREQ=YEARLY;UNTIL=20301201T120000Z": "ogni anno · fino al 2030-12-01",
}
for regola, attesa in RICORRENZE.items():
    letta = campo(primo("DTSTART:20261201T090000Z", f"RRULE:{regola}"), "Si ripete")
    es.controlla(f"[ricorrenza] {regola} -> «{letta}»", letta == attesa)
letta = campo(primo("DTSTART:20261208T090000Z", "RRULE:FREQ=MONTHLY;BYDAY=2TU"), "Si ripete")
es.controlla(f"[ricorrenza] BYDAY=2TU, secondo martedì del mese: «{letta}»", letta == "ogni mese · il 2º mar")
serie = ics("DTSTART:20261201T090000Z", "RRULE:FREQ=DAILY", "SUMMARY:Serie").replace("END:VCALENDAR\r\n", "") + ics(
    "RECURRENCE-ID:20261203T090000Z", "DTSTART:20261203T140000Z", "SUMMARY:Spostata").replace("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n", "")
letti = [(x["titolo"], x["inizio"]) for x in m.elementi_ics(serie)]
es.controlla(f"[ricorrenza] l'occorrenza spostata è un elemento a sé ({letti})",
             letti == [("Serie", locale(2026, 12, 1, 9, 0)), ("Spostata", locale(2026, 12, 3, 14, 0))])

# ---------- inviti, avvisi annidati, righe spezzate, caratteri protetti ----------
e = primo("SUMMARY:Riunione\\, budget\\; bilancio", "DTSTART:20261201T090000Z", "LOCATION:Sala A",
          "DESCRIPTION:Prima riga\\nseconda rig", " a lunga", 'ORGANIZER;CN="Prova, Anna":mailto:anna@prova.example',
          "ATTENDEE;CN=Luca;PARTSTAT=ACCEPTED:mailto:luca@prova.example",
          "ATTENDEE;PARTSTAT=DECLINED:MAILTO:sara@prova.example", "STATUS:CONFIRMED", "CATEGORIES:Lavoro,Budget",
          "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Promemoria", "SUMMARY:Avviso", "END:VALARM")
es.controlla(f"[invito] virgole e punti e virgola nel titolo «{e['titolo']}»", e["titolo"] == "Riunione, budget; bilancio")
es.controlla("[invito] riga spezzata ricomposta e VALARM ignorato", e["descrizione"] == "Prima riga\nseconda riga lunga")
es.controlla("[invito] organizzatore con la virgola nel nome", campo(e, "Organizzatore") == "Prova, Anna <anna@prova.example>")
es.controlla("[invito] partecipanti con la risposta", campo(e, "Partecipanti") ==
             "Luca <luca@prova.example> (accettato)\nsara@prova.example (rifiutato)")
es.controlla("[invito] stato e categorie", campo(e, "Stato") == "confermato" and campo(e, "Categorie") == "Lavoro, Budget")
letta = primo("DTSTART:20261201T090000Z", "DESCRIPTION:C:\\\\nuovi\\\\note.txt")["descrizione"]
es.controlla(f"[testo] «\\\\n» è una barra seguita da n, non un a capo (letto {letta!r})", letta == "C:\\nuovi\\note.txt")

# ---------- attività ----------
e = primo("SUMMARY:Pagare F24", "DUE:20261216T110000Z", "STATUS:NEEDS-ACTION", "PRIORITY:1", "PERCENT-COMPLETE:50", comp="VTODO")
es.controlla("[attività] scadenza, stato, priorità, completamento", e["tipo"] == "attivita" and
             e["inizio"] == campo(e, "Scadenza") == locale(2026, 12, 16, 11, 0) and campo(e, "Stato") == "da fare" and
             campo(e, "Priorità") == "alta" and campo(e, "Completamento") == "50%")
e = primo("SUMMARY:x", "DUE;VALUE=DATE:20261216", comp="VTODO")
es.controlla(f"[attività] scadenza a giorno intero senza un finto orario (letto «{e['inizio']}»)",
             e["inizio"] == campo(e, "Scadenza") == "2026-12-16")
e = primo("SUMMARY:x", "DTSTART:20261210T080000Z", "DUE;VALUE=DATE:20261216", comp="VTODO")
es.controlla("[attività] inizio con l'orario e scadenza a giorno intero", e["inizio"] == "2026-12-16" and
             campo(e, "Inizio") == locale(2026, 12, 10, 8, 0))

# ---------- file completo -> importazione -> indice ----------
base = cartella_temp("ics")
testo = ics("SUMMARY:Città", "DTSTART;TZID=Europe/Rome:20261201T100000", "RRULE:FREQ=WEEKLY", testa=("X-WR-CALNAME:Lavoro",))
for nome, dati in {"utf8": testo.encode(), "bom": b"\xef\xbb\xbf" + testo.encode(), "cp1252": testo.encode("cp1252")}.items():
    p = scrivi_file(os.path.join(base, f"{nome}.ics"), dati)
    ok, info = m.importa_posta(p, os.path.join(base, "dest-" + nome))
    _posta, el = indicizza(m, os.path.join(base, "dest-" + nome))
    letti = [(r["tipo"], r["cartella"], r["titolo"], r["inizio"]) for r in el]
    es.controlla(f"[indice, {nome}] {letti}", ok and letti == [("evento", "Calendario/Lavoro", "Città", locale(2026, 12, 1, 9, 0))])
es.controlla("file rovinato: nessun elemento e nessun errore", m.elementi_ics("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:a") == [])
es.fine()
