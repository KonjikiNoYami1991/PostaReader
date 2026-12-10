"""Crea latest.json: manifest con versione, nomi, indirizzi, dimensioni e SHA-256 dei pacchetti di una release.

Viene allegato a ogni release con un nome fisso, quindi l'ultima versione si trova sempre a
  https://github.com/<proprietario>/<repo>/releases/latest/download/latest.json
(senza l'API di GitHub e senza il suo limite di 60 richieste l'ora).

Uso: python packaging/genera_latest_json.py <cartella pacchetti> <tag> <proprietario/repo>
"""
import datetime
import hashlib
import json
import os
import re
import sys

TIPI = [  # (chiave, espressione sul nome del file, sistema, descrizione)
    ("windows-setup", r"-windows-x64-setup\.exe$", "windows", "Installer Windows (Inno Setup)"),
    ("windows-msi", r"-windows-x64\.msi$", "windows", "Pacchetto MSI Windows"),
    ("windows-portable", r"-windows-x64\.exe$", "windows", "Eseguibile portable Windows"),
    ("macos-arm64", r"-macOS-arm64\.dmg$", "macos", "macOS Apple Silicon"),
    ("macos-x86_64", r"-macOS-x86_64\.dmg$", "macos", "macOS Intel"),
    ("linux-appimage", r"-x86_64\.AppImage$", "linux", "Linux AppImage"),
    ("linux-tar", r"-linux-x86_64\.tar\.gz$", "linux", "Linux, archivio con installazione nel menu"),
]


def sha256(percorso):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def manifest(cartella, tag, repo):
    pacchetti = {}
    for nome in sorted(os.listdir(cartella)):
        percorso = os.path.join(cartella, nome)
        if not os.path.isfile(percorso):
            continue
        for chiave, regola, sistema, descrizione in TIPI:
            if re.search(regola, nome):
                pacchetti[chiave] = {
                    "file": nome,
                    "sistema": sistema,
                    "descrizione": descrizione,
                    "url": f"https://github.com/{repo}/releases/download/{tag}/{nome}",
                    "dimensione": os.path.getsize(percorso),
                    "sha256": sha256(percorso),
                }
                break
    return {
        "nome": "PostaReader",
        "versione": tag.lstrip("v"),
        "tag": tag,
        "pubblicata": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pagina": f"https://github.com/{repo}/releases/tag/{tag}",
        "pacchetti": pacchetti,
    }


if __name__ == "__main__":
    cartella, tag, repo = sys.argv[1], sys.argv[2], sys.argv[3]
    dati = manifest(cartella, tag, repo)
    with open(os.path.join(cartella, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(dati, ensure_ascii=False, indent=2))
