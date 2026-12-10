"""Converte il file LICENSE (testo semplice) in RTF per la finestra della licenza dell'MSI.

Uso: python packaging/licenza_rtf.py LICENSE dist/licenza.rtf
"""
import sys


def in_rtf(testo):
    righe = []
    for riga in testo.splitlines():
        r = riga.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        r = "".join(c if ord(c) < 128 else "\\u%d?" % (ord(c) if ord(c) < 32768 else ord(c) - 65536) for c in r)
        righe.append(r + "\\par")
    return ("{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fmodern Consolas;}}\\f0\\fs16\n"
            + "\n".join(righe) + "\n}\n")


if __name__ == "__main__":
    origine, destinazione = sys.argv[1], sys.argv[2]
    with open(origine, encoding="utf-8") as f:
        testo = f.read()
    with open(destinazione, "w", encoding="ascii") as f:
        f.write(in_rtf(testo))
