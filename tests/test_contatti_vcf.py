"""Rubriche .vcf: vCard 2.1 (quoted-printable), 3.0 (Google, iCloud) e 4.0, foto, campi protetti, indice."""
import os
from _comune import carica, cartella_temp, scrivi_file, indicizza, Esito

m = carica()
es = Esito()


def vcard(*righe, versione="3.0"):
    return "\r\n".join(["BEGIN:VCARD", f"VERSION:{versione}", *righe, "END:VCARD", ""])


def primo(*righe, **kw):
    e = m.elementi_vcf(vcard(*righe, **kw))[0]
    return e, dict(e["campi"])


# ---------- 3.0 ----------
e, c = primo("FN:Anna Prova", "N:Prova;Anna;;;", "EMAIL;TYPE=INTERNET,HOME:anna@prova.example",
             "EMAIL;TYPE=WORK:anna@ufficio.example", "TEL;TYPE=CELL:+39 000 0000001", "ORG:Ditta\\, Figli\\; Soci;Acquisti",
             "TITLE:Responsabile", "ADR;TYPE=HOME:;;Via Finta 1;Paese;PR;00000;Italia", "BDAY:1980-05-17",
             "NICKNAME:Annina", "URL:https://prova.example", "NOTE:riga uno\\nriga due", "CATEGORIES:Amici")
es.controlla("[3.0] nome", e["tipo"] == "contatto" and e["titolo"] == "Anna Prova")
es.controlla("[3.0] due email con il tipo", c.get("Email") == "anna@prova.example (casa)\nanna@ufficio.example (lavoro)")
es.controlla("[3.0] telefono", c.get("Telefono") == "+39 000 0000001 (cellulare)")
es.controlla(f"[3.0] azienda con virgola e punto e virgola protetti «{c.get('Azienda')}»",
             c.get("Azienda") == "Ditta, Figli; Soci · Acquisti" == e["luogo"])
es.controlla("[3.0] indirizzo", c.get("Indirizzo") == "Via Finta 1, Paese, PR, 00000, Italia (casa)")
es.controlla("[3.0] compleanno, ruolo, soprannome, sito, gruppi",
             [c.get(k) for k in ("Compleanno", "Ruolo", "Soprannome", "Sito web", "Gruppi")] ==
             ["1980-05-17", "Responsabile", "Annina", "https://prova.example", "Amici"])
es.controlla("[3.0] nota su due righe", e["descrizione"] == "riga uno\nriga due")
es.controlla("[3.0] persone senza etichette", e["persone"] == "anna@prova.example, anna@ufficio.example, +39 000 0000001")

# ---------- iCloud: gruppi «item1.» e un parametro type ripetuto per ogni valore ----------
e, c = primo("N:Prova;Luca;Maria;Dott.;", "FN:", "item1.EMAIL;type=INTERNET:luca@prova.example", "item1.X-ABLabel:Altro",
             "TEL;type=CELL;type=VOICE;type=pref:+39 000 0000002")
es.controlla(f"[iCloud] nome composto da N quando FN è vuoto «{e['titolo']}»", e["titolo"] == "Dott. Luca Maria Prova")
es.controlla("[iCloud] prefisso «item1.» ignorato", c.get("Email") == "luca@prova.example")
es.difetto_noto(f"[iCloud] «type=CELL;type=VOICE;type=pref» resta un cellulare (letto «{c.get('Telefono')}»)",
             c.get("Telefono") == "+39 000 0000002 (cellulare)")

# ---------- 2.1 ----------
e, c = primo("N;CHARSET=UTF-8;ENCODING=QUOTED-PRINTABLE:Citt=C3=A0;Zo=C3=AB;;;",
             "FN;CHARSET=UTF-8;ENCODING=QUOTED-PRINTABLE:Zo=C3=AB =", "Citt=C3=A0", "TEL;CELL;VOICE:0000003",
             "NOTE;CHARSET=ISO-8859-1;ENCODING=QUOTED-PRINTABLE:perch=E9", versione="2.1")
es.controlla(f"[2.1] quoted-printable su due righe «{e['titolo']}»", e["titolo"] == "Zoë Città")
es.controlla("[2.1] tipo senza «TYPE=»", c.get("Telefono") == "0000003 (cellulare)")
es.controlla("[2.1] quoted-printable ISO-8859-1", e["descrizione"] == "perché")

# ---------- 4.0 e foto ----------
e, c = primo("FN:Sara", 'TEL;VALUE=uri;TYPE="voice,home":tel:+39-000-0000004', "BDAY:--0517",
             "PHOTO:data:image/png;base64,iVBORw0KGgo=", versione="4.0")
es.controlla(f"[4.0] telefono «tel:» con tipo tra virgolette ({c.get('Telefono')})", c.get("Telefono") == "+39-000-0000004 (casa)")
es.controlla("[4.0] compleanno senza anno lasciato com'è", c.get("Compleanno") == "--0517")
es.controlla("[4.0] foto data:", e.get("foto") == "data:image/png;base64,iVBORw0KGgo=")
e, _c = primo("FN:Foto", "PHOTO;ENCODING=b;TYPE=JPEG:/9j/4AAQ", " SkZJRg==")
es.controlla("[3.0] foto base64 su più righe", e.get("foto") == "data:image/jpeg;base64,/9j/4AAQSkZJRg==")

# ---------- nomi mancanti e testo protetto ----------
es.controlla("senza nome: si usa l'email", primo("EMAIL:solo@prova.example")[0]["titolo"] == "solo@prova.example")
es.controlla("senza niente: «(senza nome)»", primo("NOTE:x")[0]["titolo"] == "(senza nome)")
letta = primo("FN:x", "NOTE:C:\\\\nuovi")[0]["descrizione"]
es.difetto_noto(f"«\\\\n» è una barra seguita da n, non un a capo (letto {letta!r})", letta == "C:\\nuovi")

# ---------- file completo -> importazione -> indice ----------
base = cartella_temp("vcf")
p = scrivi_file(os.path.join(base, "rubrica.vcf"), vcard("FN:Anna Prova", "EMAIL:anna@prova.example") + "\r\n" + vcard("FN:Niccolò"))
es.controlla("rubrica.vcf riconosciuta", m.rileva_sorgente(p) == ("pim", "rubrica (.vcf)"))
ok, info = m.importa_posta(p, os.path.join(base, "dest"))
_posta, el = indicizza(m, os.path.join(base, "dest"))
letti = [(r["tipo"], r["cartella"], r["titolo"], r["persone"]) for r in el]
es.controlla(f"[indice] {letti}", ok and letti == [("contatto", "Contatti", "Anna Prova", "anna@prova.example"),
                                                   ("contatto", "Contatti", "Niccolò", "")])
es.controlla("scheda troncata: nessun elemento e nessun errore", m.elementi_vcf("BEGIN:VCARD\nFN:a") == [])
es.fine()
