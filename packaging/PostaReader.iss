; Installer Inno Setup di PostaReader (Windows x64).
; Compilazione (dopo la build "onedir" di PyInstaller, cartella dist\PostaReader):
;   ISCC /DVersione=3.5.0 /DSorgente=..\dist\PostaReader packaging\PostaReader.iss
; Risultato: dist\PostaReader-<ver>-windows-x64-setup.exe
;
; Parametri di installazione (vedi README, "Installazione automatica"):
;   /VERYSILENT /SUPPRESSMSGBOXES /NORESTART   installazione senza finestre
;   /CURRENTUSER  (predefinito) solo per l'utente, senza diritti di amministratore
;   /ALLUSERS     per tutti gli utenti, in Programmi (richiede amministratore)
;   /DIR="C:\percorso"   cartella di installazione
;   /TASKS="desktopicon" icona sul desktop        /NOICONS  niente voce nel menu Start
;   /LANG=it|en   lingua dell'installazione         /LOG="file.log"  registro
;   /CLOSEAPPLICATIONS chiude PostaReader se aperto (predefinito: sì)

#ifndef Versione
  #define Versione "0.0.0"
#endif
#ifndef Sorgente
  #define Sorgente "..\dist\PostaReader"
#endif

[Setup]
AppId={{6F4C2B1E-8D37-4A5B-9E21-3C7D5A90B4F2}
AppName=PostaReader
AppVersion={#Versione}
AppVerName=PostaReader {#Versione}
AppPublisher=PostaReader
AppPublisherURL=https://github.com/KonjikiNoYami1991/PostaReader
AppSupportURL=https://github.com/KonjikiNoYami1991/PostaReader/issues
AppUpdatesURL=https://github.com/KonjikiNoYami1991/PostaReader/releases/latest
VersionInfoVersion={#Versione}
DefaultDirName={autopf}\PostaReader
DefaultGroupName=PostaReader
DisableProgramGroupPage=yes
DisableDirPage=auto
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=PostaReader-{#Versione}-windows-x64-setup
SetupIconFile=..\PostaReader.ico
UninstallDisplayIcon={app}\PostaReader.exe
UninstallDisplayName=PostaReader
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
; Predefinito: solo per l'utente corrente (niente UAC); /ALLUSERS o la scelta iniziale per tutti gli utenti
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; Aggiornamento: toglie le librerie della versione precedente prima di copiare le nuove
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#Sorgente}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\PostaReader"; Filename: "{app}\PostaReader.exe"
Name: "{autodesktop}\PostaReader"; Filename: "{app}\PostaReader.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PostaReader.exe"; Description: "{cm:LaunchProgram,PostaReader}"; Flags: nowait postinstall skipifsilent
