<p align="center">
  <img src="docs/social-preview.png" alt="PostaReader" width="100%">
</p>

<p align="center">
  <a href="README.md">Italiano</a> · <b>English</b>
</p>

<p align="center">
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/KonjikiNoYami1991/PostaReader?style=flat-square&color=2f81f7"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/releases"><img alt="Download" src="https://img.shields.io/github/downloads/KonjikiNoYami1991/PostaReader/total?style=flat-square&color=3fb950"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/actions/workflows/build.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/KonjikiNoYami1991/PostaReader/build.yml?style=flat-square"></a>
  <a href="https://github.com/KonjikiNoYami1991/PostaReader/actions/workflows/prove.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/KonjikiNoYami1991/PostaReader/prove.yml?branch=main&label=tests&style=flat-square"></a>
  <a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-blue?style=flat-square"></a>
  <img alt="Windows · macOS · Linux" src="https://img.shields.io/badge/platforms-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-8250df?style=flat-square">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square&logo=python&logoColor=white">
</p>

# PostaReader

**Offline mail-archive viewer with digital signature verification.**
Opens exports from Zimbra, Carbonio, Gmail, Outlook, Thunderbird, Apple/iCloud (or any mbox, Maildir, `.eml`, `.ics`, `.vcf`), indexes them in a local database and lets you **search, read, print to PDF and export** messages and attachments, plus **calendar, tasks, contacts, chats, notes and files** — **no server, no mail client, no internet**: your files never leave your computer.

It ships with a **digital signature** verifier (CAdES `.p7m`, PAdES, XAdES, Italian e-invoices/FatturaPA) that builds trust chains against the **Italian AgID Trusted List (eIDAS)**, and renders Italian **PEC** (certified e-mail) the way a certified mailbox does.

> The user interface is in Italian.

> 🚀 **Getting started**: download the package for your system from the [Releases page](https://github.com/KonjikiNoYami1991/PostaReader/releases/latest) and drop your mailbox export onto the window: PostaReader does the rest.

![Home screen](docs/screenshot.png)

<table>
  <tr>
    <td width="50%"><img src="docs/screenshot-posta.png" alt="Message list with message preview, attachment and remote content blocked for privacy"></td>
    <td width="50%"><img src="docs/screenshot-calendario.png" alt="Calendar with a recurring appointment"></td>
  </tr>
  <tr>
    <td align="center"><sub>Mail: list, preview, attachments and blocked remote content</sub></td>
    <td align="center"><sub>Calendar: recurrences and attendees in plain words</sub></td>
  </tr>
</table>

## At a glance

| | |
|---|---|
| 📬 **All your mail, wherever it comes from** | Zimbra, Carbonio, Gmail, Outlook (`.pst`/`.ost`/`.msg`), Thunderbird, Apple Mail, mbox, Maildir, `.eml` |
| 📅 **Not just mail** | calendar, tasks, contacts, chats, notes and files, exportable to `.ics`, `.vcf`, `.csv` |
| 🔍 **Instant search** | local SQLite index: sender, subject, body and attachment names |
| ✍️ **Digital signatures** | CAdES, PAdES, XAdES and FatturaPA checked against the AgID Trusted List, Art. 32 eIDAS validation |
| 📨 **Readable PEC** | receipts and certification data in plain words, original message shown right away |
| 📄 **PDF + attachments** | bulk export into tidy folders, with `.p7m` contents already extracted |
| 🔒 **Offline and private** | no server, no account, no internet: your files stay on your computer |
| ♿ **Accessible** | WCAG 2.2 AA, full keyboard use, screen readers, high contrast |

## Contents

- [At a glance](#at-a-glance)
- [What's new in 3.4.6](#whats-new-in-346)
- [Features](#features)
  - [Opening mail](#opening-mail)
  - [Calendar, tasks, contacts, chats, notes and files](#calendar-tasks-contacts-chats-notes-and-files)
  - [Search and reading](#search-and-reading)
  - [Digital signatures (built-in P7MReader 3.3.2 engine)](#digital-signatures-built-in-p7mreader-332-engine)
  - [Export](#export)
  - [Interface](#interface)
  - [Accessibility (WCAG 2.2 AA / EN 301 549)](#accessibility-wcag-22-aa--en-301-549)
- [Download and install](#download-and-install)
  - [Windows: unattended install and parameters](#windows-unattended-install-and-parameters)
  - [Always download the latest version](#always-download-the-latest-version)
- [Requirements (running from source)](#requirements-running-from-source)
- [Run from source](#run-from-source)
- [Build the executable](#build-the-executable)
  - [macOS and Linux](#macos-and-linux)
  - [Windows](#windows)
- [Where data is stored](#where-data-is-stored)
- [Privacy](#privacy)
- [Code signing policy](#code-signing-policy)
- [License](#license)

## What's new in 3.4.6
- **Security: stricter certificate validation.** The packages use pyhanko-certvalidator 0.33.2, the library that checks the certificates and revocation of digital signatures. The signature of a revocation list (CRL) is also checked when the list covers the certificate of its own issuer; a list signed by a party the CA has not authorised is not accepted; certificates and lists are told apart by their fingerprint, not by the signature value, which can be copied. Updating is advised if you verify digital signatures.
- **Signature engine aligned with P7MReader 3.3.2**. The verification rules are unchanged: an outcome can differ only in the cases above.

In 3.4.5:
- **Security: updated Chromium engine.** The email preview and the PDFs use Qt WebEngine 6.140.1, with Chromium security fixes up to 158.0.8127.89 (up to 157.0.8103.50 in 3.4.4). Everyone is advised to update.
- **Certificate and Trusted List downloads are capped at 50 MB while downloading.** The cap used to apply only at the end, so a signed attachment with a malicious address in its certificate could fill the memory during verification.
- **Calendars and contacts are read better.** Correct times with time zones written by Mozilla and with every Windows time-zone name; recurrences such as the 2nd Tuesday or the last Friday of the month; all-day due dates without a made-up time; Thunderbird all-day events without an extra day; iCloud mobile numbers recognised; backslashes (`\`) in text preserved.
- **More faithful exports.** `.ics` files keep times, all-day events, task status and time-zone definitions; `.vcf` files of Zimbra and Carbonio contacts include all phone numbers, addresses, birthday, department, nickname and websites.
- **Maildir folders** with accented and other characters show their real name (“Attività”, not “Attivit&AOA-”).
- Already opened an archive with an earlier version? Use *Altro → Ricostruisci l'indice* (Rebuild index) to correct calendar and contacts; re-import the mail to correct Maildir folder names.
- **Pinned library versions** in the packages (`requirements.txt`): every build uses the same ones.
- More precise [privacy policy](PRIVACY.md) on when signature verification uses the network.

In 3.4.4:
- **Privacy: remote content blocked.** Remote images, styles and fonts in emails (including newsletter *tracking pixels*, which tell the sender when you open the email) are no longer downloaded automatically. A bar above the preview says how many items were blocked and lets you choose: **Show in this email** (*Mostra in questa mail*) or **Always show** (*Mostra sempre*), which you can undo from the same bar (*Blocca di nuovo*). The choice also applies to *Print as PDF* and *Export PDF + attachments*. Images embedded in the email are always shown; local files and network paths referenced by emails are always blocked.
- **JavaScript is now really disabled in the preview** (it was only disabled in PDF export).
- New [privacy policy](PRIVACY.md) and [code signing policy](#code-signing-policy).

In 3.4.3:
- **Windows installer and MSI**: besides the portable exe there is an **installer** (`-setup.exe`: current user without admin rights, or all users) and an **MSI package** for managed deployment (GPO, Intune, NinjaOne…). Both start faster than the portable exe and support unattended installs: see [the parameters](#windows-unattended-install-and-parameters).
- **Always the latest version**: every release carries [`latest.json`](#always-download-the-latest-version) at a fixed address, with version, links and SHA-256 of the packages, for update scripts.
- **Carbonio .zip exports**: a folder exported from the Carbonio 26.9+ webmail (*Export Archive*, .zip or .tgz) opens as is; loose messages go into a folder named after the file instead of "Root".
- **macOS 14 Sonoma** is the real minimum (PyQt6 requires it), not macOS 12 as stated before.

In 3.4.2:
- **Long names on macOS and Linux**: exports and saves no longer fail with subjects or names full of accented letters, emoji or Chinese characters (the 255-byte file-name limit is now honoured).
- **macOS system files ignored**: `._name`, `.DS_Store`, `__MACOSX` and the like, created by macOS on USB sticks, external drives, network shares (NAS) and in Finder zips, no longer show up as empty messages.
- **Accented letters written by macOS**: folders with accented names no longer appear twice and are found by search, in existing indexes too.

In 3.4.1:
- **Fix for macOS and Linux**: messages, calendars and other files with `\` in their name (or in a folder name) now open. The `\` used to be taken for a path separator, as on Windows. If an index built with 3.4.0 contains such files, rebuild it with *Ricostruisci l'indice* (Rebuild index).

In 3.4.0:
- **New name: ZimbraViewer is now PostaReader.** The program has long read mail from Zimbra, Carbonio, Gmail, Outlook, Thunderbird and Apple: now the name says so. Indexes, preferences and the Trusted List cache of earlier versions are picked up automatically, with no re-indexing; on Linux the menu install replaces the previous one.
- **Updated components**: packages built with **Python 3.15** and the latest libraries (cryptography 51.0.1, pyhanko 0.38.2, pyhanko-certvalidator 0.33.1, lxml 6.2.1, PyQt6 6.12.1).
- On macOS and Linux, no more light line under the tabs or light scroll-bar edges with a light system theme.
- Signature engine: **P7MReader 3.3.0**, the latest available (validation under Art. 32 eIDAS, ETSI outcome, signed ETSI TS 119 102-2 report).

> This is a technical validation: PostaReader is not a qualified validation service (Art. 33 eIDAS), which only a qualified trust service provider can offer.

Earlier: 3.3.0 P7MReader 3.3.0 signature engine (Art. 32 eIDAS validation, ETSI outcome and qualification, signed validation report); 3.2.2 P7MReader 3.2.1 signature engine (authentic Trusted List checked against the EU LOTL, certifier status at signing time, eIDAS qualification); 3.2.1 calendar, contacts, tasks, chats, notes and files, Carbonio and accessibility; 3.2 macOS and Linux builds. Up to 3.3.0 the program was called ZimbraViewer. Full list in the CHANGELOG at the top of the source and in the [Releases](https://github.com/KonjikiNoYami1991/PostaReader/releases).

## Features

### Opening mail
- **Automatic format detection**: drag a file or folder onto the window, use *Apri…* (Ctrl+O / Ctrl+Shift+O), or pass paths on the command line.
- **Supported sources**
  | Source | Format |
  |---|---|
  | Zimbra, Carbonio | `.tgz` / `.tar.gz` / `.tar` (REST `fmt=tgz`) or extracted folder |
  | Gmail (Google Takeout) | `.mbox` or `.zip` — folders rebuilt from `X-Gmail-Labels` |
  | Outlook | `.pst` / `.ost` (libpff), single `.msg` files (olefile, compressed RTF included) |
  | Thunderbird | mbox files and `.sbd` subfolders |
  | Apple Mail | `.mbox` mailboxes, `.emlx` files |
  | Generic | mbox, Maildir/Maildir++, `.eml`, `.zip` |
- Archives are **converted once** into a `Posta - <name>` folder of `.eml` files; afterwards that folder opens directly.
- mbox files are **streamed**, even multi-GB ones. Imports are queued, with progress and cancel.

### Calendar, tasks, contacts, chats, notes and files
Everything the export holds besides mail shows up in **sections** on the left (Mail, Calendar, Tasks, Contacts, Chat, Notes, Files, with item counts), each with folders, search, preview, print to PDF and **export to `.ics`, `.vcf` or `.csv`** (Briefcase files can be opened or saved).

| Source | What is read |
|---|---|
| Zimbra / Carbonio (`.tgz`) | appointments (`.appt`), tasks (`.task`), contacts and groups (`.meta` metadata), chats (`.chat`), notes, Briefcase |
| Google Takeout | Calendar (`.ics`), Contacts (`.vcf`), Tasks (`Tasks.json`), Keep (`.json`), Google Chat (`messages.json`) |
| Microsoft Outlook | calendar, task, contact and note items inside `.pst`/`.ost` and `.msg`; `.csv` contacts |
| Apple / iCloud | Calendar and Reminders (`.ics`), Contacts (`.vcf`) |
| Thunderbird | address book (`abook.sqlite`), local calendar (`local.sqlite`), exported `.ics`/`.vcf` |
| Any program | `.ics`, `.vcs` (events, tasks, journal), `.vcf` (vCard 2.1/3.0/4.0, quoted-printable too), contact CSV |

Time zones, all-day events, recurrences (in plain words), attendees with their replies, task priority and status. Indexes built by earlier versions are completed automatically on first open.

### Search and reading
- **SQLite** index (`postareader_index.db`) stored inside the mail folder with **relative paths**: move or copy the folder without re-indexing.
- Search across sender, recipient, subject, folder, body and **attachment names**; multiple words = AND, exact phrases in `<angle brackets>`.
- Selecting a folder also shows mail from **all its subfolders**.
- Sandboxed Chromium preview (no link navigation, JavaScript off) with inline (`cid:`) images.
- **Conversation history**: quoted/forwarded headers turned into readable separators (Outlook, Gmail, Zimbra, Thunderbird).
- **PEC**: banner with receipt type and certification data from `daticert.xml`; the original message inside `postacert.eml` is shown directly.

### Digital signatures (built-in P7MReader 3.3.2 engine)
PostaReader and [P7MReader](https://github.com/KonjikiNoYami1991/P7MReader) are sister projects that share the signature verification logic. P7MReader is dedicated to signed files only; PostaReader also applies it to email attachments.

- **CAdES** (`.p7m`, nested or base64; detached `.p7s`), **PAdES** (signed PDFs, detects changes after signing), **XAdES** (`.xml`, cryptographic check), **FatturaPA** summary. Works on **mail attachments** too, without saving them first.
- Counter-signatures and RFC 3161 **timestamps** verified (including **eIDAS-qualified** ones); expired certificates validated at signing time.
- **AgID Trusted List** as the source of trust roots: refreshed at every start, with an offline copy (also bundled), accepted only if its XAdES signature is intact and its signer is the one listed in the **EU Commission's LOTL**.
- **Certifier status at signing time** (ServiceHistory) and **"eIDAS qualification"** check (QES, AdES/QC, QSCD, signature or seal); certifier recognised by key/SKI after a renewal.
- Checks for every signature: integrity, signing-certificate binding, timestamp, validity and **key usage**, trust chain (Trusted List + system store: Windows, macOS keychain, Linux distribution CAs + CAs added in P7MReader), OCSP/CRL revocation in soft-fail mode, algorithms, Trusted List, qualification.
- **Art. 32 eIDAS validation** (requirements a–h and par. 2, pseudonym) with **ETSI EN 319 102-1** outcome and **ETSI TS 119 172-4** qualification; **ETSI TS 119 102-2** XML report, optionally signed with your own `.p12`/`.pfx` certificate (XAdES + PAdES PDF).
- Clear outcomes: **Verified / Warning / Invalid**, with the list of checks for every signature; accessible **CSV/HTML** reports with the qualification, the validation and the Trusted List used.

### Export
- **Export PDF + attachments** (bulk on checked messages or a single one): for each message a folder `YYYY.MM.DD HH.mm.ss <subject>` containing the PDF, attachments (original `.p7m` **and** extracted document), a `Dettagli mail.txt` with headers and verification results, and unpacked `postacert.eml`.
- File names valid on Windows, macOS and Linux, within Windows' 260-character path limit (exports can be copied anywhere).

### Interface
- Dark theme, **single-instance** window (new launches hand their paths to the open window), long jobs in **non-modal** dialogs that can be minimised to the status bar.

### Accessibility (WCAG 2.2 AA / EN 301 549)
- **Keyboard**: focus always visible; arrow keys in sections, folders and lists (the preview follows); **Space** checks, **Enter** opens; Menu key / Shift+F10 for actions; **F6** moves between window areas; **F1** lists every shortcut.
- **Screen readers** (NVDA, JAWS, Narrator, VoiceOver, Orca): names and descriptions for icon-only buttons, fields, tables, progress bars and preview; result counts are reported; preview pages declare their language.
- **Vision**: text contrast ≥ 4.5:1 and control borders ≥ 3:1; **high-contrast theme** (*Accessibilità* menu, or automatic when enabled in the OS); **text zoom** with Ctrl+ / Ctrl- / Ctrl+0, preview included.
- **Motion**: animations stop by themselves after 5 seconds and can be switched off with *Riduci le animazioni* (automatic when the OS asks for reduced motion).

## Download and install

Ready-made builds are on the **Releases** page (or in the *Artifacts* of the **Build** workflow under Actions). They are **standalone**: Python, Qt and Chromium are bundled, nothing else to install.

| System | File | How to start |
|---|---|---|
| **Windows 10/11** (x64), installer *(recommended)* | `PostaReader-<ver>-windows-x64-setup.exe` | double-click; installs for the current user without admin rights (or for all users) |
| **Windows 10/11** (x64), MSI for managed deployment | `PostaReader-<ver>-windows-x64.msi` | double-click or `msiexec` (GPO, Intune, NinjaOne…) |
| **Windows 10/11** (x64), portable | `PostaReader-<ver>-windows-x64.exe` | double-click, no install (slower start: it unpacks itself every time) |
| **macOS 14+** Apple Silicon (M1…M4) | `PostaReader-<ver>-macOS-arm64.dmg` | open the `.dmg`, drag the app to *Applications* |
| **macOS 14+** Intel | `PostaReader-<ver>-macOS-x86_64.dmg` | same as above |
| **Linux** x86_64 (Debian 12+, Ubuntu 22.04+, Fedora 36+, Arch, Manjaro, openSUSE…) | `PostaReader-<ver>-x86_64.AppImage` | `chmod +x`, then double-click |
| **Linux** x86_64, menu install | `PostaReader-<ver>-linux-x86_64.tar.gz` | extract and run `./installa-linux.sh` |

**macOS** – the app is not signed with an Apple Developer certificate, so macOS blocks it on first launch: open *System Settings → Privacy & Security* and click **Open Anyway** (once). Or, from Terminal:

```bash
xattr -dr com.apple.quarantine /Applications/PostaReader.app
```

On macOS files also open via *Open With → PostaReader* or by dropping them on the Dock icon.

**Linux (AppImage)**

```bash
chmod +x PostaReader-*-x86_64.AppImage
```

```bash
./PostaReader-*-x86_64.AppImage
```

Without FUSE the AppImage still starts with `--appimage-extract-and-run`, or use the `.tar.gz`. The `.tar.gz` installs for the current user only (`~/.local/opt/postareader`, with a menu entry and the `postareader` command); remove it with `./installa-linux.sh --rimuovi`.
On distributions that forbid user namespaces to non-installed programs (e.g. Ubuntu 23.10+ with AppArmor) the Chromium sandbox of the preview is disabled automatically; previews still run with JavaScript off and non-navigable links.

**Windows** – packages are not signed with a code-signing certificate yet (see the [code signing policy](#code-signing-policy)), so SmartScreen may show *"Windows protected your PC"*: click **More info → Run anyway**. The installer and the MSI use the same program folder: install one *or* the other, not both.

### Windows: unattended install and parameters

**Installer** (`-setup.exe`, Inno Setup):

```powershell
.\PostaReader-<ver>-windows-x64-setup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER
```

| Parameter | Effect |
|---|---|
| `/VERYSILENT` (`/SILENT` shows progress only) | no windows |
| `/SUPPRESSMSGBOXES` `/NORESTART` | no message boxes, no reboot |
| `/CURRENTUSER` *(default)* | current user only, in `%LOCALAPPDATA%\Programs\PostaReader`, no admin needed |
| `/ALLUSERS` | all users, in `C:\Program Files\PostaReader` (admin required) |
| `/DIR="C:\path"` | install folder |
| `/TASKS="desktopicon"` | desktop icon |
| `/NOICONS` | no Start menu entry |
| `/LANG=it` · `/LANG=en` | setup language |
| `/LOG="C:\path\setup.log"` | setup log |
| `/CLOSEAPPLICATIONS` · `/NOCLOSEAPPLICATIONS` | close (default) or not a running PostaReader |

Silent uninstall: `"%LOCALAPPDATA%\Programs\PostaReader\unins000.exe" /VERYSILENT` (or `C:\Program Files\PostaReader\unins000.exe` for all-users installs). A newer `-setup.exe` upgrades the existing install.

**MSI** (WiX):

```powershell
msiexec /i PostaReader-<ver>-windows-x64.msi /qn /norestart
```

| Parameter | Effect |
|---|---|
| `/qn` (`/qb` shows progress only) | no windows |
| *(always)* | all users, in `C:\Program Files\PostaReader` (admin required; for a per-user install use the `-setup.exe`) |
| `INSTALLFOLDER="C:\path"` | install folder |
| `DESKTOPSHORTCUT=1` | desktop icon |
| `/l*v "C:\path\msi.log"` | verbose log |

Uninstall: `msiexec /x PostaReader-<ver>-windows-x64.msi /qn`. A newer MSI replaces the previous one automatically (*major upgrade*, same UpgradeCode); exit code `3010` means "success, reboot required".

### Always download the latest version

Every release (from 3.4.3 on) also carries **`latest.json`**, always with the same name, so this address never changes:

```
https://github.com/KonjikiNoYami1991/PostaReader/releases/latest/download/latest.json
```

It holds the version, the date and, for each package, file name, direct URL, size and **SHA-256** (keys: `windows-setup`, `windows-msi`, `windows-portable`, `macos-arm64`, `macos-x86_64`, `linux-appimage`, `linux-tar`; the field names are in Italian: `versione`, `pacchetti`, `file`, `url`, `dimensione`, `sha256`). A script (PowerShell, Bash…) reads `latest.json`, compares `versione` with the installed one, downloads `url` and checks `sha256` before installing. It is a plain github.com download, so it does not count against the GitHub API limit of 60 requests per hour. The API works too: `https://api.github.com/repos/KonjikiNoYami1991/PostaReader/releases/latest` (`assets[].browser_download_url`, plus `assets[].digest` with the SHA-256).

## Requirements (running from source)

- **Windows 10/11**, **macOS 14+** or **Linux** with a graphical desktop (X11 or Wayland)
- **Python 3.12+** (tested with 3.13, 3.14 and 3.15)

| Package | Purpose | Required |
|---|---|---|
| `PyQt6`, `PyQt6-WebEngine` | UI and preview | ✅ |
| `asn1crypto`, `pyhanko`, `pyhanko-certvalidator`, `cryptography`, `lxml` | signature verification | optional |
| `olefile` | Outlook `.msg` | optional |
| `libpff-python` | Outlook `.pst` / `.ost` | optional |

Without an optional library everything else still works: signatures show as *Not verified* and `.pst` files give a clear message.

## Run from source

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-pst.txt
```

`requirements.txt` lists the libraries at the exact versions used for the tests and the packages; `requirements-pst.txt` is optional and adds `.pst`/`.ost` support.

```bash
python PostaReader.py
```

Command line (any mix of files and folders):

```bash
python PostaReader.py "C:\Mail\export" backup.tgz takeout.zip outlook.pst mail.msg document.p7m
```

## Build the executable

PyInstaller does not cross-compile: each build is made on its own OS. The easiest way is the **GitHub Actions** workflow `.github/workflows/build.yml`, which builds every version in parallel: start it from *Actions → Build → Run workflow*, typing the tag to create in the *release* field (e.g. `v3.4.0`) to also get the Release with all packages attached, or push a `v*` tag. The build downloads the latest AgID Trusted List by itself and bundles it.

### macOS and Linux

```bash
./build_postareader.sh
```

It creates a `.venv-build` virtual environment, installs the dependencies and uses `PostaReader.spec`:
- **macOS** → `dist/PostaReader.app` and `dist/PostaReader-<ver>-macOS-<arch>.dmg` (for the architecture of the Mac it runs on);
- **Linux** → `dist/PostaReader-<ver>-x86_64.AppImage` and `dist/PostaReader-<ver>-linux-x86_64.tar.gz`. For an AppImage that runs on many distributions, build on the one with the oldest glibc you want to support (the workflow uses Ubuntu 22.04).

Dependency versions are pinned in `requirements-build.txt`. `libpff-python` (for `.pst`, in `requirements-pst.txt`) usually comes precompiled; where no ready-made package exists it needs a C compiler (`build-essential` / `gcc` / Xcode Command Line Tools), and if it cannot be installed the build continues without `.pst` support. Icons `PostaReader.png` / `.icns` are regenerated with `python packaging/genera_icone.py`.

### Windows

`build_postareader.bat` installs the dependencies (versions pinned in `requirements-build.txt`) and builds the exe with PyInstaller, including icon and version info (`version_info.txt`):

```bash
build_postareader.bat
```

```bash
build_postareader.bat onedir
```

The first produces a single `dist\PostaReader.exe`; `onedir` produces a folder (faster start-up). The `PostaReader.ico` icon is generated on the first run of the `.py` if missing.

The installer and the MSI are built from the `onedir` build (`dist\PostaReader` folder) with [Inno Setup](https://jrsoftware.org/isinfo.php) and [WiX Toolset 5](https://wixtoolset.org/):

```powershell
ISCC /DVersione=<ver> /DSorgente=$PWD\dist\PostaReader packaging\PostaReader.iss
```

```powershell
dotnet tool install -g wix --version 5.0.2; wix extension add -g WixToolset.UI.wixext/5.0.2
python packaging\licenza_rtf.py LICENSE dist\licenza.rtf
wix build packaging\PostaReader.wxs -arch x64 -culture it-IT -ext WixToolset.UI.wixext -d Versione=<ver> -d Radice=$PWD -bindpath Sorgente=$PWD\dist\PostaReader -o dist\PostaReader-<ver>-windows-x64.msi
```

## Where data is stored

| What | Where |
|---|---|
| Mail index | `postareader_index.db` inside the mail folder |
| AgID Trusted List and EU LOTL | `TSL-IT.xml` and `eu-lotl.xml` in Windows `%LOCALAPPDATA%\PostaReader\` · macOS `~/Library/Caches/PostaReader/` · Linux `~/.cache/PostaReader/` |
| Signature settings | read (never written) from `P7MReader/impostazioni.json` in `%APPDATA%` (Windows), `~/Library/Application Support` (macOS) or `~/.config` (Linux), if present |
| UI preferences | QSettings: registry (Windows), `~/Library/Preferences` (macOS), `~/.config/PostaReader` (Linux) |
| Attachments opened on the fly | temp folder, cleaned up on exit |

## Privacy

PostaReader has no telemetry and sends no emails, documents or usage data to anyone. It goes online only for the Trusted Lists (AgID and EU) and for the certificates (intermediates and revocation) of the signatures you verify or export with emails; remote email content is loaded only if you ask for it. Details in the [privacy policy](PRIVACY.md).

## Code signing policy

Windows packages (installer, MSI and portable exe) are **not signed** with a code-signing certificate, which is why SmartScreen may warn on first run. Signing is planned for the future.

All packages are built by GitHub Actions from this repository, with no manual steps. For every file, the release page and [`latest.json`](#always-download-the-latest-version) list the **SHA-256**: compare it to check that the downloaded file is exactly the published one, for example in PowerShell with `Get-FileHash .\PostaReader-<ver>-windows-x64-setup.exe`. Changes proposed by others (pull requests) are reviewed before they are merged.

## License

Released under the **GNU GPL v3.0** — see [LICENSE](LICENSE).
