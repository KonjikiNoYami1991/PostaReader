#!/usr/bin/env bash
# Installa PostaReader (versione in cartella) per l'utente corrente, senza permessi di amministratore:
#   programma in ~/.local/opt/postareader, comando "postareader" in ~/.local/bin, voce nel menu delle applicazioni.
# Uso:  ./installa-linux.sh            (installa/aggiorna)
#       ./installa-linux.sh --rimuovi  (disinstalla)
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/opt/postareader"
BIN="$HOME/.local/bin"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONE="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/256x256/apps"

if [ "${1:-}" = "--rimuovi" ]; then
    rm -rf "$DEST" "$BIN/postareader" "$APPS/postareader.desktop" "$ICONE/postareader.png"
    command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" || true
    echo "PostaReader rimosso."
    exit 0
fi

# installazione col nome precedente del programma (ZimbraViewer fino alla 3.3.0): si sostituisce
rm -rf "$HOME/.local/opt/zimbraviewer" "$BIN/zimbraviewer" "$APPS/zimbraviewer.desktop" "$ICONE/zimbraviewer.png"

mkdir -p "$DEST" "$BIN" "$APPS" "$ICONE"
rm -rf "$DEST"/*
cp -a "$QUI/PostaReader/." "$DEST/"
ln -sf "$DEST/PostaReader" "$BIN/postareader"
cp "$QUI/postareader.png" "$ICONE/postareader.png"
sed "s|^Exec=.*|Exec=\"$DEST/PostaReader\" %F|" "$QUI/postareader.desktop" > "$APPS/postareader.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" || true
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q "${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor" || true
echo "PostaReader installato: lo trovi nel menu delle applicazioni o col comando 'postareader'."
case ":$PATH:" in *":$BIN:"*) ;; *) echo "Nota: aggiungi $BIN al PATH per usare il comando da terminale.";; esac
