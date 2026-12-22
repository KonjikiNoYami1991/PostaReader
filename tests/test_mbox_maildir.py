"""Caselle mbox (Thunderbird, Gmail Takeout, Apple Mail) e Maildir (Dovecot): riconoscimento con cerca_sorgenti,
conversione con importa_posta, indice con IndexerWorker."""
import os
from _comune import carica, cartella_temp, scrivi_file, indicizza, Esito

m = carica()
base = cartella_temp("mbox")
es = Esito()
SEP = "From mittente@prova.example Tue Dec 01 10:00:00 2026\n"


def mail(oggetto, corpo="ciao\n", extra=""):
    return (f"From: Anna Prova <anna@prova.example>\nTo: ufficio@prova.example\nSubject: {oggetto}\n"
            f"Date: Tue, 01 Dec 2026 10:00:00 +0100\n{extra}MIME-Version: 1.0\n"
            f"Content-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n\n{corpo}")


def mbox(*messaggi):
    return "".join(SEP + x + "\n" for x in messaggi)


def importa(sorgente, nome):
    dest = os.path.join(base, "dest-" + nome)
    ok, info = m.importa_posta(sorgente, dest)
    posta, _elementi = indicizza(m, dest)
    es.controlla(f"[{nome}] importazione riuscita senza errori ({info})", ok and not info["errori"])
    es.controlla(f"[{nome}] tutte le mail convertite sono nell'indice ({len(posta)})", len(posta) == info["convertite"])
    return posta


def cartelle(posta):
    return sorted((r["cartella"], r["oggetto"]) for r in posta)


# ---------- mbox singolo: separatori, «From » nel testo, a capo Windows ----------
corpo = "Prima riga\nFrom qui in poi il testo continua\n\n>From l'inizio, riga protetta\n>>From citata due volte\nfine perché sì\n"
p = scrivi_file(os.path.join(base, "Clienti.mbox"), mbox(mail("Uno", corpo), mail("Due"), mail("Tre")))
es.controlla("Clienti.mbox riconosciuto come casella mbox", m.rileva_sorgente(p)[0] == "mbox")
posta = importa(p, "singolo")
es.controlla(f"[singolo] tre mail nella cartella «Clienti» ({cartelle(posta)})",
             cartelle(posta) == [("Clienti", "Due"), ("Clienti", "Tre"), ("Clienti", "Uno")])
testo = next((r["corpo"] for r in posta if r["oggetto"] == "Uno"), "").replace("\r\n", "\n")
es.controlla("[singolo] «From » a metà paragrafo non spezza la mail", "From qui in poi" in testo and "fine perché sì" in testo)
es.controlla("[singolo] «>From » torna «From » e «>>From » torna «>From »",
             "\nFrom l'inizio" in testo and "\n>From citata" in testo and ">>From" not in testo)

p = scrivi_file(os.path.join(base, "Windows.mbox"), mbox(mail("Uno"), mail("Due")).replace("\n", "\r\n"))
es.controlla("[a capo Windows] due mail", [o for _c, o in cartelle(importa(p, "crlf"))] == ["Due", "Uno"])

# ---------- Gmail Takeout: le etichette diventano cartelle ----------
ETICHETTE = {"Ricevuta": ("Inbox,Opened", "Posta in arrivo"), "Spedita": ("Sent,Opened", "Posta inviata"),
             "Buttata": ("Trash,Lavoro", "Cestino"), "Pratica": ("Inbox,Lavoro,Unread", "Lavoro"),
             "Virgola": ('"Rossi, Bianchi",Opened', "Rossi, Bianchi"), "Sola": ("Archived,Opened", "Archivio"),
             "Accento": ("=?UTF-8?Q?Attivit=C3=A0?=", "Attività")}
p = scrivi_file(os.path.join(base, "Tutti i messaggi.mbox"),
                mbox(*(mail(o, extra=f"X-Gmail-Labels: {et}\n") for o, (et, _c) in ETICHETTE.items())))
trovate = {r["oggetto"]: r["cartella"] for r in importa(p, "gmail")}
for oggetto, (et, attesa) in ETICHETTE.items():
    es.controlla(f"[gmail] etichette «{et}» -> «{trovate.get(oggetto)}»", trovate.get(oggetto) == attesa)

# ---------- profilo Thunderbird e casella di Apple Mail ----------
tb = os.path.join(base, "thunderbird")
scrivi_file(os.path.join(tb, "Inbox"), mbox(mail("Arrivata")))
scrivi_file(os.path.join(tb, "Inbox.msf"), "From indice di Mork, da ignorare\n" * 3)
scrivi_file(os.path.join(tb, "Inbox.sbd", "Clienti"), mbox(mail("Offerta")))
scrivi_file(os.path.join(tb, "Sent"), mbox(mail("Inviata")))
scrivi_file(os.path.join(tb, "Drafts"), "")
scrivi_file(os.path.join(tb, "Apple.mbox", "mbox"), mbox(mail("Mela")))
sorgenti = sorted((t, os.path.relpath(x, tb).replace(os.sep, "/"), c) for t, x, c in m.cerca_sorgenti(tb))
attese = [("mbox", "Apple.mbox/mbox", "Apple"), ("mbox", "Inbox", "Inbox"),
          ("mbox", "Inbox.sbd/Clienti", "Inbox/Clienti"), ("mbox", "Sent", "Sent")]
es.controlla(f"[thunderbird] sorgenti trovate {sorgenti}", sorgenti == attese)
es.controlla("[thunderbird] cartella da convertire", m.rileva_sorgente(tb)[0] == "cartella_da_convertire")
trovate = cartelle(importa(tb, "thunderbird"))
es.controlla(f"[thunderbird] cartelle in italiano {trovate}", trovate == [
    ("Apple", "Mela"), ("Posta in arrivo", "Arrivata"), ("Posta in arrivo/Clienti", "Offerta"), ("Posta inviata", "Inviata")])

# ---------- Maildir++ (Dovecot) ----------
md = os.path.join(base, "Maildir")
FLAG = ";2," if os.name == "nt" else ":2,"            # su Windows i due punti non possono stare in un nome di file


def maildir(cartella, **messaggi):
    d = os.path.join(md, cartella) if cartella else md
    for sub in ("cur", "new", "tmp"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    for n, (sub, oggetto) in enumerate(messaggi.items(), 1):
        nome = f"17960000{n:02d}.M1P1.server.example" + (FLAG + "S" if sub == "cur" else "")
        scrivi_file(os.path.join(d, sub, nome), mail(oggetto))


maildir("", cur="Letta", new="Nuova", tmp="Incompleta")
maildir(".Sent", cur="Spedita")
maildir(".Lavoro.Clienti", new="Preventivo")
maildir(".Attivit&AOA-", cur="Codificata")
scrivi_file(os.path.join(md, "dovecot-uidlist"), "3 V1 N4\n1 :1796000001.M1P1.server.example\n")
es.controlla("[maildir] cartella da convertire", m.rileva_sorgente(md)[0] == "cartella_da_convertire")
tipi = [t for t, _p, _c in m.cerca_sorgenti(md)]
es.controlla(f"[maildir] cinque mail, senza tmp né file di servizio ({len(tipi)})", tipi == ["maildir"] * 5)
trovate = {o: c for c, o in cartelle(importa(md, "maildir"))}
for oggetto, attesa in {"Letta": "Posta in arrivo", "Nuova": "Posta in arrivo", "Spedita": "Posta inviata",
                        "Preventivo": "Lavoro/Clienti"}.items():
    es.controlla(f"[maildir] «{oggetto}» in «{trovate.get(oggetto)}»", trovate.get(oggetto) == attesa)
es.controlla(f"[maildir] cartella «.Attivit&AOA-» (UTF-7 modificato di IMAP) mostrata come «Attività» "
             f"(«{trovate.get('Codificata')}»)", trovate.get("Codificata") == "Attività")
NOMI = {"R&-D": "R&D", "&ZeVnLIqe-": "日本語", "Ricerca & sviluppo": "Ricerca & sviluppo", "a&b-c": "a&b-c", "&2D3eAA-": "😀"}
letti = {k: m._da_utf7_imap(k) for k in NOMI}
es.controlla(f"[maildir] altri nomi IMAP, anche non codificati {letti}", letti == NOMI)

# ---------- annullamento e casella vuota ----------
grande = scrivi_file(os.path.join(base, "Grande.mbox"), mbox(*(mail(f"n{i}") for i in range(450))))
dest = os.path.join(base, "dest-annullata")
ok, info = m.importa_posta(grande, dest, annullato=lambda: True)
es.controlla(f"[annullata] si ferma prima della fine ({info['convertite']} su 450)", not ok and info["convertite"] < 450)
passi = []
ok, info = m.importa_posta(grande, os.path.join(base, "dest-grande"), lambda f, t: passi.append(f))
es.controlla("[grande] 450 mail, avanzamento crescente fino al 100%",
             ok and info["convertite"] == 450 and passi == sorted(passi) and passi[-1] == 1.0)
vuota = os.path.join(base, "vuota")
os.makedirs(vuota)
try:
    m.importa_posta(vuota, os.path.join(base, "dest-vuota"))
    es.controlla("[vuota] cartella senza posta segnalata", False)
except ValueError as e:
    es.controlla(f"[vuota] cartella senza posta segnalata ({e})", True)
es.fine()
