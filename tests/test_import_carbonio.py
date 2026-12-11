"""Importazione degli export .zip di Zimbra/Carbonio (fmt=zip, con e senza .meta, con e senza cartella radice)."""
import os
import json
import sqlite3
import zipfile
from _comune import carica, cartella_temp, Esito

m = carica()
base = cartella_temp("carbonio")
EML = ("From: a@example.com\nTo: b@example.com\nSubject: {s}\nDate: Tue, 01 Dec 2026 10:00:00 +0100\n"
       "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\n\nciao {s}\n")
ICS = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:1\r\nSUMMARY:Riunione\r\n"
       "DTSTART:20261201T100000Z\r\nDTEND:20261201T110000Z\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
CASI = {
    # export REST fmt=zip (meta=0 predefinito): una cartella per ogni cartella, .eml numerati
    "meta0_cartelle": {"Inbox/0000000257-Fattura.eml": EML.format(s="Fattura"),
                       "Inbox/Clienti/0000000300-Offerta.eml": EML.format(s="Offerta"),
                       "Inbox/Attività/0000000301-Àccento.eml": EML.format(s="Àccento"),
                       "Calendar/0000000400-Riunione.ics": ICS},
    # export di una sola cartella, senza cartella radice
    "Clienti-20261210": {"0000000257-Fattura.eml": EML.format(s="Fattura"),
                         "Sotto/0000000259-Nota.eml": EML.format(s="Nota")},
    "Inbox": {"0000000257-Fattura.eml": EML.format(s="Fattura"), "Inbox/0000000260-Doppia.eml": EML.format(s="Doppia")},
    "meta0_radice": {"0000000257-Fattura.eml": EML.format(s="Fattura"), "0000000258-Bolla.eml": EML.format(s="Bolla")},
    # come il .tgz (meta=1): .eml + .eml.meta
    "meta1": {"Inbox/0000000257-Fattura.eml": EML.format(s="Fattura"),
              "Inbox/0000000257-Fattura.eml.meta": json.dumps({"type": "message", "Path": "/Inbox"})},
}

esito = Esito()
for nome, voci in CASI.items():
    z = os.path.join(base, nome + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for k, v in voci.items():
            zf.writestr(k, v)
    dest = os.path.join(base, nome)
    ok, info = m.importa_posta(z, dest, lambda f, t: None, lambda: False)
    esito.controlla(f"[{nome}] importazione riuscita ({info})", ok)
    db = os.path.join(dest, m.NOME_DB)
    m.DatabaseManager(db).close()
    m.IndexerWorker(dest, db).run()
    c = sqlite3.connect(db)
    oggetti = sorted(o for (o,) in c.execute("SELECT oggetto FROM emails"))
    c.close()
    attesi = sorted(k.rsplit("-", 1)[1][:-4] for k in voci if k.endswith(".eml"))
    esito.controlla(f"[{nome}] mail indicizzate {oggetti} = {attesi}", oggetti == attesi)
esito.fine()
