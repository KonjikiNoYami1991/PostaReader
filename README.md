<p align="center">
  <img src="docs/social-preview.png" alt="PostaReader" width="100%">
</p>

<p align="center">
  <b>Italiano</b> · <a href="README.en.md">English</a>
</p>

<p align="center">
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/KonjikiNoYami1991/PostaReader?style=flat-square&color=2f81f7"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/releases"><img alt="Download" src="https://img.shields.io/github/downloads/KonjikiNoYami1991/PostaReader/total?style=flat-square&color=3fb950"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/actions/workflows/build.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/KonjikiNoYami1991/PostaReader/build.yml?style=flat-square"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/actions/workflows/prove.yml"><img alt="Prove" src="https://img.shields.io/github/actions/workflow/status/KonjikiNoYami1991/PostaReader/prove.yml?branch=main&label=prove&style=flat-square"></a>
  <a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/licenza-GPL--3.0-blue?style=flat-square"></a>
  <img alt="Windows · macOS · Linux" src="https://img.shields.io/badge/sistemi-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-8250df?style=flat-square">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square&logo=python&logoColor=white">
</p>

# PostaReader

**Lettore locale di archivi di posta con verifica delle firme digitali.**
Apre l'export di Zimbra, Carbonio, Gmail, Outlook, Thunderbird, Apple/iCloud (o qualsiasi mbox, Maildir, `.eml`, `.ics`, `.vcf`), lo indicizza in un database locale e permette di **cercare, leggere, stampare in PDF ed esportare** mail e allegati, ma anche **calendario, attività, contatti, chat, note e file** — **senza server, senza client di posta e senza internet**: i file restano sul tuo computer.

Integra un verificatore di **firme digitali** (CAdES `.p7m`, PAdES, XAdES, FatturaPA) con catena di fiducia verso la **Trusted List AgID (eIDAS)**, e mostra le **PEC** come in una casella certificata.

> 🚀 **Per iniziare**: scarica il pacchetto del tuo sistema dalla [pagina delle Releases](https://github.com/KonjikiNoYami1991/PostaReader/releases/latest) e trascina sulla finestra l'export della tua casella: al resto pensa PostaReader.

![Schermata iniziale](docs/screenshot.png)

<table>
  <tr>
    <td width="50%"><img src="docs/screenshot-posta.png" alt="Elenco della posta con anteprima del messaggio, allegato e contenuti esterni bloccati per la privacy"></td>
    <td width="50%"><img src="docs/screenshot-calendario.png" alt="Calendario con un appuntamento ricorrente"></td>
  </tr>
  <tr>
    <td align="center"><sub>Posta: elenco, anteprima, allegati e contenuti esterni bloccati</sub></td>
    <td align="center"><sub>Calendario: ricorrenze e partecipanti in chiaro</sub></td>
  </tr>
</table>

## In breve

| | |
|---|---|
| 📬 **Tutta la posta, ovunque venga** | Zimbra, Carbonio, Gmail, Outlook (`.pst`/`.ost`/`.msg`), Thunderbird, Apple Mail, mbox, Maildir, `.eml` |
| 📅 **Non solo mail** | calendario, attività, contatti, chat, note e file, esportabili in `.ics`, `.vcf`, `.csv` |
| 🔍 **Ricerca istantanea** | indice SQLite locale: mittente, oggetto, corpo e nomi degli allegati |
| ✍️ **Firme digitali** | CAdES, PAdES, XAdES e FatturaPA verificate sulla Trusted List AgID, convalida art. 32 eIDAS |
| 📨 **PEC leggibili** | ricevute e dati di certificazione in chiaro, messaggio originale mostrato subito |
| 📄 **PDF + allegati** | esportazione massiva in cartelle ordinate, con i `.p7m` già estratti |
| 🔒 **Offline e privato** | niente server, niente account, niente internet: i file restano sul tuo computer |
| ♿ **Accessibile** | WCAG 2.2 AA, tastiera completa, lettori di schermo, alto contrasto |

## Indice

- [In breve](#in-breve)
- [Novità della 3.4.6](#novità-della-346)
- [Funzionalità](#funzionalità)
  - [Apertura della posta](#apertura-della-posta)
  - [Calendario, attività, contatti, chat, note e file](#calendario-attività-contatti-chat-note-e-file)
  - [Ricerca e lettura](#ricerca-e-lettura)
  - [Firme digitali (motore del P7MReader 3.3.2 integrato)](#firme-digitali-motore-del-p7mreader-332-integrato)
  - [Esportazione](#esportazione)
  - [Interfaccia](#interfaccia)
  - [Accessibilità (WCAG 2.2 AA / EN 301 549)](#accessibilità-wcag-22-aa--en-301-549)
- [Download e installazione](#download-e-installazione)
  - [Windows: installazione automatica e parametri](#windows-installazione-automatica-e-parametri)
  - [Scaricare sempre l'ultima versione](#scaricare-sempre-lultima-versione)
- [Requisiti (avvio da sorgente)](#requisiti-avvio-da-sorgente)
- [Avvio da sorgente](#avvio-da-sorgente)
- [Compilare l'eseguibile](#compilare-leseguibile)
  - [macOS e Linux](#macos-e-linux)
  - [Windows](#windows)
- [Dove salva i dati](#dove-salva-i-dati)
- [Privacy](#privacy)
- [Code signing policy](#code-signing-policy)
- [Licenza](#licenza)

## Novità della 3.4.6
- **Sicurezza: convalida dei certificati più rigorosa.** I pacchetti usano pyhanko-certvalidator 0.33.2, la libreria che controlla certificati e revoche delle firme digitali. La firma delle liste di revoca (CRL) si controlla anche quando la lista riguarda il certificato di chi l'ha emessa; una lista firmata da un soggetto non autorizzato dalla CA non viene accettata; certificati e liste si distinguono dall'impronta e non dal valore della firma, che si può copiare. Aggiornare è consigliato a chi verifica firme digitali.
- **Motore delle firme allineato al P7MReader 3.3.2**. Le regole di verifica non cambiano: un esito può essere diverso solo nei casi qui sopra.

Nella 3.4.5:
- **Sicurezza: motore Chromium aggiornato.** L'anteprima delle mail e i PDF usano Qt WebEngine 6.140.1, con le correzioni di sicurezza di Chromium fino alla 158.0.8127.89 (nella 3.4.4 fino alla 157.0.8103.50). Aggiornare è consigliato a tutti.
- **Download di certificati e Trusted List limitati a 50 MB già durante lo scaricamento.** Prima il limite si applicava solo alla fine, e un allegato firmato con un indirizzo malevolo nel certificato poteva riempire la memoria durante la verifica.
- **Calendari e contatti letti meglio.** Orari giusti anche con i fusi scritti da Mozilla e con tutti i nomi di Windows; ricorrenze come «il 2º mar» o «l'ultimo ven» del mese; scadenze a giorno intero senza un orario finto; giorni interi di Thunderbird senza un giorno in più; cellulari di iCloud riconosciuti; barre inverse (`\`) nei testi conservate.
- **Esportazione più fedele.** Gli `.ics` conservano ora, giorni interi, stato delle attività e definizioni dei fusi; i `.vcf` dei contatti Zimbra e Carbonio hanno tutti i telefoni, gli indirizzi, il compleanno, il reparto, il soprannome e i siti.
- **Cartelle Maildir** con accenti e altri caratteri mostrate con il loro nome («Attività» e non «Attivit&AOA-»).
- Hai già aperto un archivio con una versione precedente? Per correggere calendario e contatti usa *Altro → Ricostruisci l'indice*; per i nomi delle cartelle Maildir reimporta la posta.
- **Librerie a versione fissa** nei pacchetti (`requirements.txt`): ogni compilazione usa le stesse.
- [Informativa privacy](PRIVACY.md) più precisa su quando la verifica delle firme usa la rete.

Nella 3.4.4:
- **Privacy: contenuti esterni bloccati.** Immagini, stili e font remoti delle mail (compresi i *pixel spia* delle newsletter, che avvisano il mittente quando apri la mail) non si scaricano più da soli. Una barra sopra l'anteprima dice quanti ne ho bloccati e lascia scegliere: **Mostra in questa mail** oppure **Mostra sempre** (da lì si torna anche indietro con *Blocca di nuovo*). La scelta vale anche per *Stampa come PDF* ed *Esporta PDF + allegati*. Le immagini incorporate nella mail si vedono sempre; file locali e percorsi di rete richiamati dalle mail restano sempre bloccati.
- **JavaScript disattivato davvero nell'anteprima** (prima lo era solo nell'esportazione in PDF).
- Nuova [informativa privacy](PRIVACY.md) e [code signing policy](#code-signing-policy).

Nella 3.4.3:
- **Installer e MSI per Windows**: oltre all'exe portable ci sono un **installer** (`-setup.exe`: per il solo utente senza diritti di amministratore, o per tutti) e un **pacchetto MSI** per la distribuzione aziendale (GPO, Intune, NinjaOne…). Entrambi si avviano più in fretta del portable e si installano anche in modo silenzioso: vedi [i parametri](#windows-installazione-automatica-e-parametri).
- **Sempre l'ultima versione**: ogni release ha [`latest.json`](#scaricare-sempre-lultima-versione) a un indirizzo fisso, con versione, link e SHA-256 dei pacchetti, per gli script di aggiornamento.
- **Export .zip di Carbonio**: la cartella esportata dalla webmail di Carbonio 26.9+ (*Esporta archivio*, .zip o .tgz) si apre così com'è; le mail sciolte finiscono in una cartella con il nome del file invece che in "Root".
- **macOS 14 Sonoma** è il minimo reale (lo richiede PyQt6), non macOS 12 come indicato prima.

Nella 3.4.2:
- **Nomi lunghi su macOS e Linux**: esportazioni e salvataggi non falliscono più con oggetti o nomi pieni di accenti, emoji o caratteri cinesi (il limite di 255 byte per nome ora è rispettato).
- **File di sistema di macOS ignorati**: `._nome`, `.DS_Store`, `__MACOSX` e simili, creati da macOS su chiavette, dischi esterni, cartelle di rete (NAS) e negli zip del Finder, non compaiono più come mail vuote.
- **Lettere accentate scritte da macOS**: le cartelle con accenti non compaiono più due volte e si trovano con la ricerca, anche negli indici già creati.

Nella 3.4.1:
- **Correzione per macOS e Linux**: le mail, i calendari e gli altri file con `\` nel nome (o nel nome di una cartella) ora si aprono. Prima il `\` veniva preso per un separatore di percorso, come su Windows. Se un indice creato con la 3.4.0 contiene file così, ricostruiscilo con *Ricostruisci l'indice*.

Nella 3.4.0:
- **Nuovo nome: ZimbraViewer ora si chiama PostaReader.** Il programma legge da tempo la posta di Zimbra, Carbonio, Gmail, Outlook, Thunderbird e Apple: il nome ora lo dice. Gli indici, le preferenze e la cache della Trusted List delle versioni precedenti vengono ripresi da soli, senza reindicizzare; su Linux l'installazione nel menu sostituisce quella precedente.
- **Componenti aggiornati**: pacchetti compilati con **Python 3.15** e le librerie più recenti (cryptography 51.0.1, pyhanko 0.38.2, pyhanko-certvalidator 0.33.1, lxml 6.2.1, PyQt6 6.12.1).
- Su macOS e Linux sparite la riga chiara sotto le schede e i bordi chiari delle barre di scorrimento con il tema di sistema chiaro.
- Motore delle firme: **P7MReader 3.3.0**, l'ultima versione disponibile (convalida secondo l'art. 32 eIDAS, esito ETSI, rapporto ETSI TS 119 102-2 firmato).

> La convalida è tecnica: PostaReader non è un servizio di convalida qualificato (art. 33 eIDAS), che può offrire solo un prestatore di servizi fiduciari qualificato.

Novità precedenti: 3.3.0 motore delle firme del P7MReader 3.3.0 (convalida art. 32 eIDAS, esito e qualificazione ETSI, rapporto di convalida firmato); 3.2.2 motore delle firme del P7MReader 3.2.1 (Trusted List autentica con la LOTL UE, stato del certificatore alla data della firma, qualificazione eIDAS); 3.2.1 calendario, contatti, attività, chat, note e file, Carbonio e accessibilità; 3.2 versioni per macOS e Linux. Fino alla 3.3.0 il programma si chiamava ZimbraViewer. L'elenco completo è nel CHANGELOG in testa al sorgente e nelle [Releases](https://github.com/KonjikiNoYami1991/PostaReader/releases).

## Funzionalità

### Apertura della posta
- **Formato riconosciuto da solo**: trascina un file o una cartella sulla finestra, oppure usa *Apri…* (Ctrl+O / Ctrl+Maiusc+O) o la riga di comando.
- **Sorgenti supportate**
  | Sorgente | Formato |
  |---|---|
  | Zimbra, Carbonio | `.tgz` / `.tar.gz` / `.tar` (REST `fmt=tgz`) o cartella estratta |
  | Gmail (Google Takeout) | `.mbox` o `.zip` — cartelle ricostruite dalle etichette `X-Gmail-Labels` |
  | Outlook | `.pst` / `.ost` (libpff), singole `.msg` (olefile, anche RTF compresso) |
  | Thunderbird | file mbox e sottocartelle `.sbd` |
  | Apple Mail | caselle `.mbox`, file `.emlx` |
  | Generico | mbox, Maildir/Maildir++, `.eml`, `.zip` |
- Gli archivi vengono **convertiti una volta sola** in una cartella `Posta - <nome>` di `.eml`; le volte successive si apre direttamente.
- mbox letti **in streaming**, anche di molti GB. Importazioni in coda, con avanzamento e annullo.

### Calendario, attività, contatti, chat, note e file
Tutto ciò che l'export contiene oltre alla posta compare in **sezioni** a sinistra (Posta, Calendario, Attività, Contatti, Chat, Note, File, con il numero di elementi), ognuna con cartelle, ricerca, anteprima, stampa in PDF ed **esportazione in `.ics`, `.vcf` o `.csv`** (i file della Valigetta si aprono o si salvano).

| Da dove | Cosa viene letto |
|---|---|
| Zimbra / Carbonio (`.tgz`) | appuntamenti (`.appt`), attività (`.task`), contatti e gruppi (metadati `.meta`), chat (`.chat`), note, Valigetta (Briefcase) |
| Google Takeout | Calendar (`.ics`), Contatti (`.vcf`), Tasks (`Tasks.json`), Keep (`.json`), Google Chat (`messages.json`) |
| Microsoft Outlook | elementi di calendario, attività, contatti e note dentro `.pst`/`.ost` e `.msg`; contatti `.csv` |
| Apple / iCloud | Calendario e Promemoria (`.ics`), Contatti (`.vcf`) |
| Thunderbird | rubrica (`abook.sqlite`), calendario locale (`local.sqlite`), `.ics`/`.vcf` esportati |
| Qualsiasi programma | `.ics`, `.vcs` (eventi, attività, diario), `.vcf` (vCard 2.1/3.0/4.0, anche quoted-printable), CSV di contatti |

Eventi con fuso orario, giorni interi, ricorrenze (in chiaro: «ogni settimana · lun, mer»), partecipanti con risposta, priorità e stato delle attività. Gli indici creati dalle versioni precedenti vengono completati in automatico alla prima apertura.

### Ricerca e lettura
- Indice **SQLite** (`postareader_index.db`) dentro la cartella, con **percorsi relativi**: la cartella si può spostare o copiare senza re-indicizzare.
- Ricerca su mittente, destinatario, oggetto, cartella, corpo e **nomi degli allegati**; più parole = AND, frasi esatte tra `<parentesi angolari>`.
- Selezionando una cartella si vedono anche le mail di **tutte le sottocartelle**.
- Anteprima Chromium sicura (link non navigabili, JavaScript spento) con immagini incorporate (`cid:`).
- **Storico della conversazione**: intestazioni dei messaggi citati/inoltrati trasformate in separatori leggibili (Outlook, Gmail, Zimbra, Thunderbird).
- **PEC**: fascia con il tipo di ricevuta e i dati di certificazione letti da `daticert.xml`; il messaggio originale in `postacert.eml` viene mostrato direttamente.

### Firme digitali (motore del P7MReader 3.3.2 integrato)
PostaReader e [P7MReader](https://github.com/KonjikiNoYami1991/P7MReader) sono progetti fratelli: condividono la logica di verifica delle firme. P7MReader è dedicato ai soli file firmati, PostaReader la applica anche agli allegati delle mail.

- **CAdES** (`.p7m`, anche annidati o in base64; `.p7s` detached), **PAdES** (PDF firmati, con rilevamento modifiche dopo la firma), **XAdES** (`.xml`, verifica crittografica), riepilogo **FatturaPA**. Funziona anche sugli **allegati delle mail**, senza salvarli prima.
- Controfirme e **marche temporali** RFC 3161 verificate (anche **qualificate eIDAS**); validazione alla data di firma per i certificati scaduti.
- **Trusted List AgID** come fonte delle radici: aggiornata a ogni avvio, con copia offline (anche inclusa nel pacchetto), accettata solo se la sua firma XAdES è integra e il firmatario è quello indicato dalla **LOTL della Commissione UE**.
- **Stato del certificatore alla data della firma** (storico ServiceHistory) e controllo **«Qualificazione eIDAS»** (QES, AdES/QC, QSCD, firma o sigillo); certificatore riconosciuto anche per chiave/SKI dopo un rinnovo.
- Controlli per ogni firma: integrità, legame firma-certificato, marca temporale, validità e **uso della chiave**, catena di fiducia (Trusted List + archivio di sistema: Windows, portachiavi macOS, CA della distribuzione Linux + CA aggiunte nel P7MReader), revoca OCSP/CRL in soft-fail, algoritmi, Trusted List, qualificazione.
- **Convalida art. 32 eIDAS** (requisiti a–h e par. 2, pseudonimo) con esito **ETSI EN 319 102-1** e qualificazione **ETSI TS 119 172-4**; rapporto **ETSI TS 119 102-2** in XML, anche firmato con un tuo certificato `.p12`/`.pfx` (XAdES + PDF PAdES).
- Esiti chiari: **Verificato / Attenzione / Non valido**, con l'elenco dei controlli per ogni firma; report **CSV/HTML** accessibili, con la qualificazione, la convalida e la Trusted List usata.

### Esportazione
- **Esporta PDF + allegati** (massiva sulle mail spuntate o sulla singola mail): per ogni mail una cartella `AAAA.MM.GG HH.mm.ss <oggetto>` con PDF, allegati (`.p7m` originale **e** documento estratto), `Dettagli mail.txt` con intestazioni ed esiti delle verifiche, e `postacert.eml` scompattato.
- Nomi file validi su Windows, macOS e Linux, adattati al limite dei 260 caratteri di Windows (le esportazioni si copiano ovunque).

### Interfaccia
- Tema scuro, finestra **a istanza singola** (le nuove aperture vengono passate alla finestra già aperta), lavori lunghi in finestre **non modali** riducibili nella barra di stato.

### Accessibilità (WCAG 2.2 AA / EN 301 549)
- **Tastiera**: focus sempre visibile; frecce in sezioni, cartelle ed elenchi (l'anteprima segue); **Spazio** spunta, **Invio** apre; tasto Menu / Maiusc+F10 per le azioni; **F6** passa tra le zone della finestra; **F1** elenca tutte le scorciatoie.
- **Lettori di schermo** (NVDA, JAWS, Assistente vocale, VoiceOver, Orca): nomi e descrizioni per pulsanti con sola icona, campi, tabelle, barre di avanzamento e anteprima; conteggi dei risultati segnalati; pagine dell'anteprima in italiano dichiarato.
- **Vista**: contrasto del testo ≥ 4,5:1 e dei bordi dei controlli ≥ 3:1; **tema ad alto contrasto** (menu *Accessibilità* o automatico se attivo nel sistema); **zoom del testo** con Ctrl+ / Ctrl- / Ctrl+0, anche nell'anteprima.
- **Movimento**: le animazioni si fermano da sole dopo 5 secondi e si spengono con *Riduci le animazioni* (automatico se il sistema chiede meno movimento).

## Download e installazione

Le versioni pronte si scaricano dalla pagina **Releases** (oppure dagli *Artifacts* del workflow **Build** nella scheda Actions). Sono **standalone**: Python, Qt e Chromium sono inclusi, non serve installare altro.

| Sistema | File | Come si avvia |
|---|---|---|
| **Windows 10/11** (x64), installer *(consigliato)* | `PostaReader-<ver>-windows-x64-setup.exe` | doppio clic; si installa per il solo utente senza diritti di amministratore (o per tutti gli utenti) |
| **Windows 10/11** (x64), MSI per distribuzione aziendale | `PostaReader-<ver>-windows-x64.msi` | doppio clic o `msiexec` (GPO, Intune, NinjaOne…) |
| **Windows 10/11** (x64), portable | `PostaReader-<ver>-windows-x64.exe` | doppio clic, niente installazione (avvio più lento: si scompatta a ogni apertura) |
| **macOS 14+** Apple Silicon (M1…M4) | `PostaReader-<ver>-macOS-arm64.dmg` | apri il `.dmg` e trascina l'app in *Applicazioni* |
| **macOS 14+** Intel | `PostaReader-<ver>-macOS-x86_64.dmg` | come sopra |
| **Linux** x86_64 (Debian 12+, Ubuntu 22.04+, Fedora 36+, Arch, Manjaro, openSUSE…) | `PostaReader-<ver>-x86_64.AppImage` | `chmod +x` e doppio clic |
| **Linux** x86_64, installazione nel menu | `PostaReader-<ver>-linux-x86_64.tar.gz` | estrai ed esegui `./installa-linux.sh` |

**macOS** – l'app non è firmata con un certificato Apple Developer, quindi al primo avvio macOS la blocca: apri *Impostazioni di Sistema → Privacy e sicurezza* e premi **Apri comunque** (una volta sola). In alternativa, da Terminale:

```bash
xattr -dr com.apple.quarantine /Applications/PostaReader.app
```

Su macOS i file si aprono anche con *Apri con → PostaReader* o trascinandoli sull'icona nel Dock.

**Linux (AppImage)**

```bash
chmod +x PostaReader-*-x86_64.AppImage
```

```bash
./PostaReader-*-x86_64.AppImage
```

Se il sistema non ha FUSE l'AppImage si avvia comunque con `--appimage-extract-and-run`, oppure usa il `.tar.gz`. Il `.tar.gz` si installa per il solo utente (in `~/.local/opt/postareader`, con voce nel menu e comando `postareader`) e si rimuove con `./installa-linux.sh --rimuovi`.
Sulle distribuzioni che vietano i namespace utente ai programmi non installati (es. Ubuntu 23.10+ con AppArmor) la sandbox di Chromium dell'anteprima viene disattivata automaticamente; le anteprime restano comunque senza JavaScript e con link non navigabili.

**Windows** – i pacchetti non sono ancora firmati con un certificato di code signing (vedi la [code signing policy](#code-signing-policy)), quindi SmartScreen può mostrare *"Windows ha protetto il PC"*: premi **Ulteriori informazioni → Esegui comunque**. Installer e MSI usano la stessa cartella di programma: installa l'uno *o* l'altro, non entrambi.

### Windows: installazione automatica e parametri

**Installer** (`-setup.exe`, Inno Setup):

```powershell
.\PostaReader-<ver>-windows-x64-setup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER
```

| Parametro | Effetto |
|---|---|
| `/VERYSILENT` (`/SILENT` mostra solo l'avanzamento) | nessuna finestra |
| `/SUPPRESSMSGBOXES` `/NORESTART` | nessun messaggio, nessun riavvio |
| `/CURRENTUSER` *(predefinito)* | solo per l'utente, in `%LOCALAPPDATA%\Programs\PostaReader`, senza amministratore |
| `/ALLUSERS` | per tutti gli utenti, in `C:\Program Files\PostaReader` (serve l'amministratore) |
| `/DIR="C:\percorso"` | cartella di installazione |
| `/TASKS="desktopicon"` | icona sul desktop |
| `/NOICONS` | nessuna voce nel menu Start |
| `/LANG=it` · `/LANG=en` | lingua dell'installazione |
| `/LOG="C:\percorso\setup.log"` | registro dell'installazione |
| `/CLOSEAPPLICATIONS` · `/NOCLOSEAPPLICATIONS` | chiude (predefinito) o no PostaReader se è aperto |

Disinstallazione silenziosa: `"%LOCALAPPDATA%\Programs\PostaReader\unins000.exe" /VERYSILENT` (o `C:\Program Files\PostaReader\unins000.exe` se installato per tutti). Un nuovo `-setup.exe` aggiorna l'installazione esistente.

**MSI** (WiX):

```powershell
msiexec /i PostaReader-<ver>-windows-x64.msi /qn /norestart
```

| Parametro | Effetto |
|---|---|
| `/qn` (`/qb` mostra solo l'avanzamento) | nessuna finestra |
| *(sempre)* | per tutti gli utenti, in `C:\Program Files\PostaReader` (serve l'amministratore; per il solo utente usa il `-setup.exe`) |
| `INSTALLFOLDER="C:\percorso"` | cartella di installazione |
| `DESKTOPSHORTCUT=1` | icona sul desktop |
| `/l*v "C:\percorso\msi.log"` | registro dettagliato |

Disinstallazione: `msiexec /x PostaReader-<ver>-windows-x64.msi /qn`. L'MSI di una versione nuova sostituisce da solo la precedente (*major upgrade*, stesso UpgradeCode); il codice di uscita `3010` vuol dire "riuscito, serve un riavvio".

### Scaricare sempre l'ultima versione

Ogni release (dalla 3.4.3) ha anche **`latest.json`**, sempre con lo stesso nome, quindi l'indirizzo non cambia mai:

```
https://github.com/KonjikiNoYami1991/PostaReader/releases/latest/download/latest.json
```

Contiene versione, data e, per ogni pacchetto, nome del file, indirizzo diretto, dimensione e **SHA-256**:

```json
{
  "nome": "PostaReader",
  "versione": "X.Y.Z",
  "tag": "vX.Y.Z",
  "pubblicata": "AAAA-MM-GGThh:mm:ssZ",
  "pagina": "https://github.com/KonjikiNoYami1991/PostaReader/releases/tag/vX.Y.Z",
  "pacchetti": {
    "windows-msi": {
      "file": "PostaReader-X.Y.Z-windows-x64.msi",
      "sistema": "windows",
      "descrizione": "Pacchetto MSI Windows",
      "url": "https://github.com/KonjikiNoYami1991/PostaReader/releases/download/vX.Y.Z/PostaReader-X.Y.Z-windows-x64.msi",
      "dimensione": 200000000,
      "sha256": "…"
    }
  }
}
```

Chiavi dei pacchetti: `windows-setup`, `windows-msi`, `windows-portable`, `macos-arm64`, `macos-x86_64`, `linux-appimage`, `linux-tar`. Uno script (PowerShell, Bash…) legge `latest.json`, confronta `versione` con quella installata, scarica `url` e controlla `sha256` prima di installare. È un download normale da github.com, quindi non conta nel limite di 60 richieste l'ora dell'API di GitHub. In alternativa c'è l'API: `https://api.github.com/repos/KonjikiNoYami1991/PostaReader/releases/latest` (campo `assets[].browser_download_url`, e `assets[].digest` con lo SHA-256).

## Requisiti (avvio da sorgente)

- **Windows 10/11**, **macOS 14+** o **Linux** con desktop grafico (X11 o Wayland)
- **Python 3.12+** (testato con 3.13, 3.14 e 3.15)

| Pacchetto | Uso | Obbligatorio |
|---|---|---|
| `PyQt6`, `PyQt6-WebEngine` | interfaccia e anteprima | ✅ |
| `asn1crypto`, `pyhanko`, `pyhanko-certvalidator`, `cryptography`, `lxml` | verifica firme | facoltativo |
| `olefile` | Outlook `.msg` | facoltativo |
| `libpff-python` | Outlook `.pst` / `.ost` | facoltativo |

Senza una libreria facoltativa il resto funziona: le firme risultano *Non verificato* e i `.pst` danno un messaggio chiaro.

## Avvio da sorgente

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-pst.txt
```

`requirements.txt` contiene le librerie con la versione esatta usata per le prove e per i pacchetti; `requirements-pst.txt` è facoltativo e aggiunge i `.pst`/`.ost`.

```bash
python PostaReader.py
```

Riga di comando (file e cartelle in qualsiasi combinazione):

```bash
python PostaReader.py "C:\Mail\export" backup.tgz takeout.zip outlook.pst mail.msg documento.p7m
```

## Compilare l'eseguibile

PyInstaller non fa cross-compilazione: ogni versione si compila sul proprio sistema. Il modo più semplice è il workflow **GitHub Actions** `.github/workflows/build.yml`, che compila tutte le versioni in parallelo: avvialo da *Actions → Build → Run workflow*, scrivendo nel campo *release* il tag da creare (es. `v3.4.0`) per ottenere anche la Release con tutti i pacchetti, oppure crea un tag `v*`. La build scarica da sola la Trusted List AgID più recente da includere nei pacchetti.

### macOS e Linux

```bash
./build_postareader.sh
```

Crea un ambiente virtuale `.venv-build`, installa le dipendenze e usa `PostaReader.spec`:
- **macOS** → `dist/PostaReader.app` e `dist/PostaReader-<ver>-macOS-<arch>.dmg` (per l'architettura del Mac su cui gira);
- **Linux** → `dist/PostaReader-<ver>-x86_64.AppImage` e `dist/PostaReader-<ver>-linux-x86_64.tar.gz`. Per un'AppImage compatibile con più distribuzioni compila sulla distribuzione con la glibc più vecchia da supportare (il workflow usa Ubuntu 22.04).

Le versioni delle dipendenze sono fissate in `requirements-build.txt`. `libpff-python` (per i `.pst`, in `requirements-pst.txt`) di solito arriva già compilato; dove manca il pacchetto pronto serve un compilatore C (`build-essential` / `gcc` / Xcode Command Line Tools), e se l'installazione non riesce la build prosegue senza supporto `.pst`. Le icone `PostaReader.png` / `.icns` si rigenerano con `python packaging/genera_icone.py`.

### Windows

Lo script `build_postareader.bat` installa le dipendenze (versioni fissate in `requirements-build.txt`) e crea l'exe con PyInstaller, con icona e informazioni di versione (`version_info.txt`):

```bash
build_postareader.bat
```

```bash
build_postareader.bat onedir
```

Il primo crea un singolo `dist\PostaReader.exe`; `onedir` crea una cartella (avvio più veloce). L'icona `PostaReader.ico` viene generata al primo avvio del `.py` se manca.

Installer e MSI si creano dalla build `onedir` (cartella `dist\PostaReader`), con [Inno Setup](https://jrsoftware.org/isinfo.php) e [WiX Toolset 5](https://wixtoolset.org/):

```powershell
ISCC /DVersione=<ver> /DSorgente=$PWD\dist\PostaReader packaging\PostaReader.iss
```

```powershell
dotnet tool install -g wix --version 5.0.2; wix extension add -g WixToolset.UI.wixext/5.0.2
python packaging\licenza_rtf.py LICENSE dist\licenza.rtf
wix build packaging\PostaReader.wxs -arch x64 -culture it-IT -ext WixToolset.UI.wixext -d Versione=<ver> -d Radice=$PWD -bindpath Sorgente=$PWD\dist\PostaReader -o dist\PostaReader-<ver>-windows-x64.msi
```

## Dove salva i dati

| Cosa | Dove |
|---|---|
| Indice della posta | `postareader_index.db` dentro la cartella della posta |
| Trusted List AgID e LOTL UE | `TSL-IT.xml` e `eu-lotl.xml` in Windows `%LOCALAPPDATA%\PostaReader\` · macOS `~/Library/Caches/PostaReader/` · Linux `~/.cache/PostaReader/` |
| Impostazioni firme | lette (senza modificarle) da `P7MReader/impostazioni.json` in `%APPDATA%` (Windows), `~/Library/Application Support` (macOS) o `~/.config` (Linux), se presente |
| Preferenze dell'interfaccia | QSettings: registro (Windows), `~/Library/Preferences` (macOS), `~/.config/PostaReader` (Linux) |
| Allegati aperti al volo | cartella temporanea, ripulita all'uscita |

## Privacy

PostaReader non ha telemetria e non invia a nessuno mail, documenti o dati d'uso. Si collega alla rete solo per le Trusted List (AgID e UE) e per i certificati (intermedi e revoca) delle firme che verifichi o che esporti con le mail; i contenuti esterni delle mail si caricano solo se lo chiedi. Dettagli nell'[informativa privacy](PRIVACY.md).

## Code signing policy

I pacchetti Windows (installer, MSI ed exe portable) **non sono firmati** con un certificato di code signing: per questo SmartScreen può avvisare al primo avvio. La firma è prevista in futuro.

Tutti i pacchetti sono compilati da GitHub Actions a partire da questo repository, senza passaggi manuali. Per ogni file, la pagina della release e [`latest.json`](#scaricare-sempre-lultima-versione) riportano lo **SHA-256**: confrontandolo puoi verificare che il file scaricato sia proprio quello pubblicato, ad esempio in PowerShell con `Get-FileHash .\PostaReader-<ver>-windows-x64-setup.exe`. Le modifiche proposte da altri (pull request) vengono riviste prima di entrare nel codice.

## Licenza

Distribuito con licenza **GNU GPL v3.0** — vedi [LICENSE](LICENSE).
