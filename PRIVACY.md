# Informativa privacy di PostaReader

*English version below.*

**In breve: PostaReader non raccoglie e non invia a nessuno dati personali, mail, documenti o statistiche d'uso. Non ha telemetria, account, pubblicità o controllo automatico degli aggiornamenti.** Tutto quello che apri resta sul tuo computer.

## Quando PostaReader usa la rete

PostaReader si collega a Internet solo nei casi elencati qui sotto. Nessuno di questi collegamenti invia il contenuto delle tue mail o dei tuoi documenti.

| Cosa | Quando | Verso dove | Cosa viene inviato |
|---|---|---|---|
| **Trusted List italiana (AgID)** e **elenco delle Trusted List UE (LOTL)** | all'avvio, in sottofondo, per verificare le firme digitali | `eidas.agid.gov.it`, `ec.europa.eu` | solo la normale richiesta di scaricamento (con il tuo indirizzo IP) |
| **Certificati intermedi e stato di revoca (OCSP/CRL)** | quando verifichi una firma digitale, e quando esporti una mail con allegati firmati (l'esportazione ne verifica le firme) | gli indirizzi scritti *dentro il certificato* del firmatario (o della marca temporale), di norma quelli del suo certificatore | per OCSP, il numero di serie del certificato da controllare; nessun dato del documento |
| **Contenuti esterni delle mail** (immagini, stili, font remoti) | **mai di base**: solo se premi *Mostra in questa mail* o *Mostra sempre* | i server scelti dal mittente della mail | la normale richiesta del browser (indirizzo IP, ora). Il mittente può capire che hai aperto la mail: per questo di base sono bloccati |

Il controllo della revoca (OCSP/CRL) si può disattivare con l'impostazione `"revoca": false` del P7MReader (file `P7MReader/impostazioni.json`), che PostaReader legge. L'impostazione non riguarda i certificati intermedi: se nella firma ne manca uno, PostaReader prova comunque a scaricarlo. Aprire o leggere una mail non avvia nessuna verifica. Senza rete PostaReader funziona lo stesso: usa la copia locale delle Trusted List e verifica le firme senza il controllo online della revoca.

I file locali e i percorsi di rete richiamati dalle mail (`file://`, `\\server\...`) non vengono mai caricati: su Windows potrebbero rivelare le credenziali di rete.

## Cosa salva sul tuo computer

| Cosa | Dove |
|---|---|
| Indice della posta (per la ricerca) | `postareader_index.db` dentro la cartella della posta che apri |
| Copia delle Trusted List | Windows `%LOCALAPPDATA%\PostaReader\` · macOS `~/Library/Caches/PostaReader/` · Linux `~/.cache/PostaReader/` |
| Preferenze dell'interfaccia (zoom, suggerimenti chiusi, scelta sui contenuti esterni, percorso – non la password – del certificato `.p12`/`.pfx` usato per firmare i rapporti) | Windows: registro (`HKCU\Software\PostaReader\PostaReader`) · macOS `~/Library/Preferences` · Linux `~/.config/PostaReader` |
| Allegati aperti al volo | cartella temporanea, cancellata alla chiusura |

Questi dati non escono dal computer. Si cancellano eliminando i file indicati, o disinstallando il programma e poi le cartelle sopra.

## Componenti di terze parti

L'anteprima delle mail usa Qt WebEngine (Chromium) con JavaScript disattivato e link non navigabili; il blocco descritto sopra vale anche per lui. I servizi interrogati per la verifica delle firme (AgID, Commissione europea, certificatori) applicano le proprie informative privacy.

## Contatti

Per domande o segnalazioni apri una [issue su GitHub](https://github.com/KonjikiNoYami1991/PostaReader/issues).

---

# PostaReader privacy policy

**In short: PostaReader does not collect or send personal data, emails, documents or usage statistics to anyone. It has no telemetry, accounts, ads or automatic update checks.** Everything you open stays on your computer.

## When PostaReader uses the network

PostaReader connects to the Internet only in the cases listed below. None of them sends the content of your emails or documents.

| What | When | Where to | What is sent |
|---|---|---|---|
| **Italian Trusted List (AgID)** and **EU List of Trusted Lists (LOTL)** | at startup, in the background, to verify digital signatures | `eidas.agid.gov.it`, `ec.europa.eu` | only the ordinary download request (with your IP address) |
| **Intermediate certificates and revocation status (OCSP/CRL)** | when you verify a digital signature, and when you export an email with signed attachments (the export verifies their signatures) | the addresses written *inside the certificate* of the signer (or of the timestamp), normally those of its certification authority | for OCSP, the serial number of the certificate being checked; no document data |
| **Remote email content** (images, styles, web fonts) | **never by default**: only if you press *Show in this email* (*Mostra in questa mail*) or *Always show* (*Mostra sempre*) | the servers chosen by the email's sender | the ordinary browser request (IP address, time). The sender may learn that you opened the email, which is why it is blocked by default |

Revocation checking (OCSP/CRL) can be turned off with the P7MReader setting `"revoca": false` (file `P7MReader/impostazioni.json`), which PostaReader reads. The setting does not cover intermediate certificates: if one is missing from the signature, PostaReader still tries to download it. Opening or reading an email never starts a verification. PostaReader works offline too: it uses its local copy of the Trusted Lists and verifies signatures without the online revocation check.

Local files and network paths referenced by emails (`file://`, `\\server\...`) are never loaded: on Windows they could leak network credentials.

## What is stored on your computer

| What | Where |
|---|---|
| Mail index (for search) | `postareader_index.db` inside the mail folder you open |
| Trusted List cache | Windows `%LOCALAPPDATA%\PostaReader\` · macOS `~/Library/Caches/PostaReader/` · Linux `~/.cache/PostaReader/` |
| Interface preferences (zoom, dismissed hints, remote content choice, path – not the password – of the `.p12`/`.pfx` certificate used to sign reports) | Windows: registry (`HKCU\Software\PostaReader\PostaReader`) · macOS `~/Library/Preferences` · Linux `~/.config/PostaReader` |
| Attachments opened on the fly | temporary folder, deleted on exit |

This data never leaves the computer. Delete the files above, or uninstall the program and then remove those folders, to erase it.

## Third-party components

The email preview uses Qt WebEngine (Chromium) with JavaScript disabled and non-navigable links; the blocking described above applies to it as well. The services contacted for signature verification (AgID, European Commission, certification authorities) apply their own privacy policies.

## Contact

For questions or reports, open a [GitHub issue](https://github.com/KonjikiNoYami1991/PostaReader/issues).
