# CLAUDE.md — note per le sessioni di sviluppo

PostaReader (ex ZimbraViewer): lettore di posta archiviata (export Zimbra/Carbonio .tgz/.zip, .eml, .msg, .pst/.ost,
.mbox) con calendario, contatti, verifica delle firme digitali (CAdES/PAdES/XAdES/JAdES/ASiC, Trusted List AgID e LOTL UE) ed
esportazione in PDF. Interfaccia e documentazione in **italiano** (README.en.md e le note di rilascio hanno anche la
parte in inglese).

## Regole del progetto

- **Si lavora direttamente su `main`**: commit e push su `main`, niente branch di sviluppo né pull request se non
  richieste esplicitamente.
- **Nessun dato personale** della persona titolare del repository nei file, nei commit, nelle note di rilascio, negli
  screenshot o nei dati di prova (niente nome, cognome, email). Dati di esempio solo inventati, con domini `.example`.
- Nessun identificativo di modello AI in commit, file o note.
- **Niente winget** (né manifest né istruzioni): scelta della titolare.
- Firma del codice: la domanda a SignPath Foundation è stata respinta (dicembre 2026, progetto ancora poco
  conosciuto; si può ripresentare più avanti). Oggi i pacchetti **non sono firmati**: il README lo dice nella sezione
  «Code signing policy» e spiega come verificare lo SHA-256. Non citare SignPath nei file finché non è approvato.
- Le build di rilascio le avvia la titolare dal sito di GitHub (vedi sotto); il workflow «Note della release» si può
  avviare dalla sessione per ripubblicare le note.

## Struttura

| Percorso | Contenuto |
|---|---|
| `PostaReader.py` | tutto il programma (PyQt6 + QtWebEngine), con `VERSIONE_APP` e `CHANGELOG` in testa |
| `PostaReader.spec`, `version_info.txt` | PyInstaller; versione Windows (`ProductName` = `PostaReader`, senza versione) |
| `requirements.txt`, `requirements-build.txt`, `requirements-pst.txt` | librerie a versione fissa: programma, compilazione (include la prima), `.pst`/`.ost` facoltativo |
| `packaging/` | Inno Setup (`.iss`), WiX (`.wxs`), AppImage, `genera_latest_json.py`, `genera_indice_readme.py` |
| `.github/workflows/build.yml` | build Windows / macOS arm64 e x86_64 / Linux; con `release` crea tag e Release |
| `.github/workflows/prove.yml` | esegue `tests/esegui_tutti.py` su Linux, Windows e macOS a ogni push su `main` che tocca il programma, `requirements.txt` o le prove |
| `.github/workflows/note_release.yml` | ripubblica le note di una release da `docs/release/<tag>.md` |
| `docs/release/vX.Y.Z.md` | note di ogni release (italiano + inglese) |
| `tests/` | prove automatiche (vedi sotto) e `tests/strumenti/` (archivio demo, screenshot del README) |
| `PRIVACY.md` | uso della rete e dati salvati in locale: va tenuto allineato al codice |

## Scelte tecniche da non perdere

- **Contenuti esterni delle mail bloccati di default** (privacy, pixel di tracciamento): `FiltroContenutiEsterni`
  (`QWebEngineUrlRequestInterceptor`) blocca http/https finché l'utente non sceglie «Mostra in questa mail» o
  «Mostra sempre» (`QSettings` `privacy/contenuti_esterni`); `file://` e navigazioni remote (meta refresh) sempre
  bloccati; JavaScript spento nell'anteprima. Anche l'export PDF rispetta la scelta.
- Le uniche connessioni automatiche sono Trusted List AgID e LOTL UE all'avvio e OCSP/CRL/AIA durante la verifica
  delle firme (avviata dall'utente o dall'esportazione di mail con allegati firmati, mai dalla sola lettura).
  `"revoca": false` del P7MReader spegne OCSP/CRL, non lo scaricamento dei certificati intermedi (AIA). Nessuna
  telemetria.
- **Motore delle firme condiviso con P7MReader** (<https://github.com/KonjikiNoYami1991/P7MReader>, progetto fratello; oggi allineato alla
  3.4.0): una correzione alla verifica in uno dei due va portata anche nell'altro, con le stesse regole e gli stessi
  esiti. Alla nuova versione allineata si aggiornano `MOTORE_FIRME` e i titoli dei README.
- **JAdES e ASiC**: ciò che non si sa verificare (evidence record, `HttpHeaders`, `crit` sconosciuti, documenti su Internet) dà
  «Attenzione» con il motivo, mai «Verificato» (`arcTst`: solo una nota); `jku`, `x5u` e `jwk` non si usano, nessun indirizzo scritto in una firma JAdES si apre.
- **Firmatari della LOTL**: `FIRMATARI_LOTL` contiene i certificati pubblicati dalla Commissione. Se cambiano il programma risale
  dalle pivot LOTL; a ogni release conviene comunque riallinearli al puntatore «EU» della LOTL.
- **WiX 5.0.2**, non 6/7 (WiX 6+ chiede la «Open Source Maintenance Fee»). MSI solo per-machine.
- **macOS 14 minimo** (le wheel di PyQt6 non supportano versioni precedenti).
- Python 3.15 nelle build.
- `latest.json` (sempre allo stesso indirizzo, `releases/latest/download/latest.json`) contiene versione, URL e
  SHA-256 dei pacchetti, per gli strumenti di aggiornamento automatico (RMM, script): il programma non lo legge.

## Librerie

Le versioni stanno **solo** nei tre file `requirements*.txt`, comprese le librerie richieste da altre librerie: workflow e
script di build leggono quei file, quindi non si scrivono nomi o versioni altrove. Per aggiornarle:

1. Elenco delle versioni più recenti compatibili con tutti i sistemi (serve `uv`; `--python-version` è la minima):

   ```bash
   printf '%s\n' PyQt6 PyQt6-WebEngine asn1crypto pyhanko pyhanko-certvalidator cryptography lxml olefile certifi \
     tzdata pyinstaller pillow libpff-python | uv pip compile --universal --python-version 3.12 -
   ```

2. Riportare le differenze nei file, controllando su PyPI che ci siano i pacchetti per Python 3.15 e macOS 14.
3. Push su `main`: **Prove** installa con `--no-deps` ed esegue `pip check`, quindi fallisce se in `requirements.txt`
   manca una libreria. PyInstaller e gli altri strumenti di compilazione si provano solo con **Build** (`release` vuoto
   = pacchetti di prova, nessuna Release).

`cryptography` non pubblica più il pacchetto per i Mac Intel: su `macos-15-intel` si compila dai sorgenti (più lento).

## Rilasciare una nuova versione

1. `PostaReader.py`: `VERSIONE_APP` e voce in testa al `CHANGELOG`; `PostaReader.spec` (`VERSIONE`);
   `version_info.txt` (filevers/prodvers e stringhe).
2. `docs/release/vX.Y.Z.md` (italiano, tabella dei pacchetti, sezione inglese).
3. README.md e README.en.md: sezione «Novità della X.Y.Z» / «What's new in X.Y.Z»; poi
   `python packaging/genera_indice_readme.py` e `python packaging/genera_indice_readme.py --controlla`.
4. Prove: `python tests/esegui_tutti.py` (devono passare tutte).
5. Commit e push su `main`. La titolare avvia **Actions → Build → Run workflow** con `release` = `vX.Y.Z`.
6. A build finita: controllare che la Release abbia gli 8 allegati (setup, msi, exe portable, 2 dmg, AppImage,
   tar.gz, latest.json), che le note coincidano col file e che gli SHA-256 di `latest.json` corrispondano ai pacchetti.
7. In testa alle note della release appena superata si aggiunge la riga che rimanda a `releases/latest` (la stessa
   delle altre) e si ripubblica con **Note della release** (input `tag`). Le più vecchie non vanno più toccate.

**Pacchetto Linux**: si compila nel container `ubuntu:22.04` su `ubuntu-latest`, perché GitHub ritira la macchina `ubuntu-22.04` il
17 aprile 2027. Serve a restare compatibili con glibc 2.35 (la build si ferma se il pacchetto ne chiede una più nuova). Il container è
minimale: una libreria nuova va aggiunta al passo «Strumenti e librerie di sistema». `AGENT_TOOLSDIRECTORY` non va tolto: senza, si
userebbe il Python della macchina, compilato per una glibc più recente.

Se un job Mac risulta «cancelled» senza essere partito, GitHub non aveva macchine libere: nella pagina dell'esecuzione si usa
**Re-run failed jobs**, che tiene i pacchetti già pronti e poi pubblica la Release. Non serve avviare una build da capo.

## Prove

```bash
python tests/esegui_tutti.py            # tutte
python tests/esegui_tutti.py firme      # solo quelle col nome che contiene «firme»
```

Servono le dipendenze del programma (`python -m pip install -r requirements.txt`). Girano senza finestre (`QT_QPA_PLATFORM=offscreen`; come root su Linux si aggiunge
`--no-sandbox` per Chromium), creano i dati in cartelle temporanee cancellate all'uscita e non usano la rete
(tranne i server HTTP locali delle prove sui contenuti esterni e sulle firme). Ogni prova stampa `OK`/`ERR` per controllo ed esce
con 0 o 1. `QApplication` va creata con `sys.argv[:1]`, non con una lista vuota: QtWebEngine altrimenti si interrompe.

Su GitHub le stesse prove girano col workflow **Prove** (Linux, Windows, macOS); prima di chiedere una build di
rilascio controllare che l'ultima esecuzione su `main` sia verde.

Screenshot del README (dati inventati):

```bash
python tests/strumenti/crea_archivio_demo.py /tmp/demo
QT_QPA_PLATFORM=offscreen python tests/strumenti/screenshot_readme.py /tmp/demo /tmp/png
QT_QPA_PLATFORM=offscreen python tests/strumenti/social_preview.py /tmp/png/mail.png docs/social-preview.png
```

`home.png`, `mail.png` e `calendario.png` vanno in `docs/screenshot.png`, `docs/screenshot-posta.png`,
`docs/screenshot-calendario.png`. La social preview va caricata anche a mano su GitHub (Settings → General →
Social preview): non c'è un'API per farlo.
