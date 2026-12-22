"""Crea file .msg di Outlook fittizi: contenitore OLE/CFB (MS-CFB, versione 3) e proprietà MAPI (MS-OXMSG).

Serve solo alle prove: scrive il minimo che le specifiche richiedono, senza Outlook. Che il contenitore sia valido
lo conferma olefile, un lettore indipendente, nella prova che lo usa.
"""
import struct
from datetime import datetime, timedelta, timezone

LIBERO, FINE, SETTORE_FAT = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD


def cfb(albero):
    """albero: {nome: byte (stream) oppure dict (cartella)} -> byte del file OLE."""
    voci = [["Root Entry", 5, LIBERO, LIBERO, LIBERO, FINE, 0]]     # nome, tipo, sinistra, destra, figlio, inizio, byte
    contenuti = {}

    def aggiungi(rami):
        """Voci di una cartella come albero binario bilanciato, nell'ordine di MS-CFB (lunghezza, poi maiuscole)."""
        ids = []
        for nome in sorted(rami, key=lambda n: (len(n), n.upper())):
            ids.append(len(voci))
            contenuto = rami[nome]
            voci.append([nome, 1 if isinstance(contenuto, dict) else 2, LIBERO, LIBERO, LIBERO, 0, 0])
            if isinstance(contenuto, dict):
                figlio = aggiungi(contenuto)
                voci[ids[-1]][4] = figlio
            else:
                contenuti[ids[-1]] = contenuto

        def radice(gruppo):
            if not gruppo:
                return LIBERO
            meta = len(gruppo) // 2
            voci[gruppo[meta]][2], voci[gruppo[meta]][3] = radice(gruppo[:meta]), radice(gruppo[meta + 1:])
            return gruppo[meta]
        return radice(ids)

    voci[0][4] = aggiungi(albero)
    settori, fat, mini, minifat = [], [], bytearray(), []

    def catena(tabella, quanti):
        inizio = len(tabella)
        tabella.extend([inizio + i + 1 for i in range(quanti - 1)] + [FINE])
        return inizio

    def scrivi(dati, riempi=b"\0"):
        blocchi = [dati[i:i + 512].ljust(512, riempi) for i in range(0, len(dati), 512)]
        settori.extend(blocchi)
        return catena(fat, len(blocchi)) if blocchi else FINE

    for i, dati in contenuti.items():
        voci[i][6] = len(dati)
        if len(dati) >= 4096:
            voci[i][5] = scrivi(dati)
        elif dati:                                                  # sotto i 4096 byte: nel «mini stream»
            voci[i][5] = catena(minifat, (len(dati) + 63) // 64)
            mini += dati + b"\0" * (-len(dati) % 64)
        else:
            voci[i][5] = FINE
    voci[0][5], voci[0][6] = scrivi(bytes(mini)), len(mini)
    inizio_minifat = scrivi(struct.pack(f"<{len(minifat)}I", *minifat), b"\xff")
    n_minifat = (len(minifat) * 4 + 511) // 512
    cartelle = b""
    for nome, tipo, sin, des, figlio, inizio, byte in voci:
        n = nome.encode("utf-16-le") + b"\0\0"
        cartelle += n.ljust(64, b"\0") + struct.pack("<HBBIII16sIQQIQ", len(n), tipo, 1, sin, des, figlio, b"", 0, 0, 0,
                                                     inizio, byte)
    while len(cartelle) % 512:
        cartelle += b"\0" * 68 + struct.pack("<III", LIBERO, LIBERO, LIBERO) + b"\0" * 48
    inizio_cartelle = scrivi(cartelle)
    n_fat = 1
    while n_fat * 128 < len(fat) + n_fat:
        n_fat += 1
    assert n_fat <= 109, "file troppo grande per questo generatore (oltre 7 MB)"
    primo_fat = len(settori)
    fat += [SETTORE_FAT] * n_fat
    fat += [LIBERO] * (n_fat * 128 - len(fat))
    settori.append(struct.pack(f"<{len(fat)}I", *fat))
    testata = struct.pack("<8s16sHHHHH6sIIIIIIIIII", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", b"", 0x3E, 3, 0xFFFE, 9, 6, b"", 0,
                          n_fat, inizio_cartelle, 0, 4096, inizio_minifat, n_minifat, FINE, 0, primo_fat)
    difat = [primo_fat + i for i in range(1, n_fat)] + [LIBERO] * (109 - n_fat)
    return testata + struct.pack("<108I", *difat) + b"".join(settori)


def _filetime(dt):
    return (dt - datetime(1601, 1, 1, tzinfo=timezone.utc)) // timedelta(microseconds=1) * 10


def proprieta(valori, intestazione):
    """valori: {id: str | bytes | int | bool | datetime con fuso} -> stream di un oggetto MAPI."""
    fisse, rami = b"\0" * intestazione, {}
    for pid, v in valori.items():
        if isinstance(v, str):
            dati, tipo = v.encode("utf-16-le"), 0x001F
        elif isinstance(v, bytes):
            dati, tipo = v, 0x0102
        else:
            tipo = 0x0040 if isinstance(v, datetime) else 0x000B if isinstance(v, bool) else 0x0003
            fisse += struct.pack("<IIQ", pid << 16 | tipo, 6, _filetime(v) if tipo == 0x0040 else int(v))
            continue
        rami[f"__substg1.0_{pid:04X}{tipo:04X}"] = dati
        fisse += struct.pack("<IIII", pid << 16 | tipo, 6, len(dati) + (2 if tipo == 0x001F else 0), 0)
    rami["__properties_version1.0"] = fisse
    return rami


def oggetto_msg(valori, destinatari=(), allegati=(), nominate=None, annidato=False):
    """Contenuto di un messaggio. destinatari: (tipo 1=A 2=Cc, nome, email); allegati: {id: valore}, oppure
    ({id: valore}, messaggio annidato); nominate: {LID: valore} (proprietà con nome numeriche)."""
    valori, mappa = dict(valori), b""
    for i, (lid, v) in enumerate((nominate or {}).items()):
        valori[0x8000 + i] = v
        mappa += struct.pack("<IHH", lid, 3 << 1, i)
    rami = proprieta(valori, 24 if annidato else 32)
    if not annidato:
        rami["__nameid_version1.0"] = {"__substg1.0_00020102": b"\0" * 16, "__substg1.0_00030102": mappa,
                                       "__substg1.0_00040102": b""}
    for i, (tipo, nome, indirizzo) in enumerate(destinatari):
        rami[f"__recip_version1.0_#{i:08X}"] = proprieta({0x0C15: tipo, 0x3001: nome, 0x39FE: indirizzo}, 8)
    for i, a in enumerate(allegati):
        campi, interno = a if isinstance(a, tuple) else (a, None)
        ramo = proprieta(campi, 8)
        if interno is not None:
            ramo["__substg1.0_3701000D"] = interno
        rami[f"__attach_version1.0_#{i:08X}"] = ramo
    return rami


def crea_msg(valori, **altri):
    return cfb(oggetto_msg(valori, **altri))
