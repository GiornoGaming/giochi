"""
Rifa' i suoni di un gioco partendo dai WAV dei pacchetti Fab, con i guadagni gia' misurati da _tools/audio/audio_standard.py.
Serve a chi scarica il gioco: niente ffmpeg, solo numpy. Stessi passi: 48 kHz, canali, taglio o loop, livello, 24 bit.

    python suoni.py <manifesto.json> <cartella dei wav sorgente> <cartella di uscita>

Voce: {"nome", "sorgente" (nome del wav), "canali", "tipo": "loop"|"colpo", "guadagno_db", "dissolvenza"}
oppure un montaggio di suoni gia' rifatti: {"nome", "monta": [["porta_sblocca_01", 0.0], ["porta_apre_01", 0.45]]}
"""
import json
import os
import struct
import sys

import numpy as np

SR = 48000


def leggi(percorso):
    """WAV PCM 16/24/32 bit o float: matrice campioni x canali tra -1 e 1, e frequenza."""
    b = open(percorso, "rb").read()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError(f"non e' un WAV: {percorso}")
    i, formato, dati = 12, None, None
    while i + 8 <= len(b):
        nome, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if nome == b"fmt ":
            tag, can, sr, _, _, bit = struct.unpack("<HHIIHH", b[i + 8:i + 24])
            if tag == 0xFFFE:
                tag = struct.unpack("<H", b[i + 32:i + 34])[0]
            formato = (tag, can, sr, bit)
        elif nome == b"data":
            dati = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    tag, can, sr, bit = formato
    dati = dati[:len(dati) // (can * bit // 8) * (can * bit // 8)]
    if tag == 3:
        x = np.frombuffer(dati, "<f4" if bit == 32 else "<f8").astype(np.float64)
    elif bit == 16:
        x = np.frombuffer(dati, "<i2") / 32768.0
    elif bit == 32:
        x = np.frombuffer(dati, "<i4") / 2147483648.0
    elif bit == 24:
        t = np.frombuffer(dati, np.uint8).reshape(-1, 3).astype(np.int32)
        x = ((t[:, 0] << 8 | t[:, 1] << 16 | t[:, 2] << 24) >> 8) / 8388608.0
    else:
        raise ValueError(f"WAV a {bit} bit non previsto: {percorso}")
    return x.reshape(-1, can), sr


def scrivi(percorso, x):
    v = np.clip(np.round(x * 8388608.0), -8388608, 8388607).astype("<i4")
    d = v.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    can = x.shape[1]
    with open(percorso, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " +
                struct.pack("<IHHIIHH", 16, 1, can, SR, SR * can * 3, can * 3, 24) + b"data" + struct.pack("<I", len(d)) + d)


def a_48k(x, sr):
    if sr == SR:
        return x
    n, m = len(x), int(round(len(x) * SR / sr))
    s = np.fft.rfft(x, axis=0)
    r = np.zeros((m // 2 + 1, x.shape[1]), complex)
    k = min(len(s), len(r))
    r[:k] = s[:k]
    return np.fft.irfft(r, m, axis=0) * (m / n)


def suono(v, x):
    if v["canali"] == 1 and x.shape[1] > 1:
        x = x.sum(axis=1, keepdims=True) * 0.5 ** 0.5      # -3 dB per canale come ffmpeg: decide dove taglia la soglia
    elif v["canali"] == 2 and x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    if v["tipo"] == "loop":
        n = int(v.get("dissolvenza", 2.0) * SR)
        if n > 0 and len(x) >= 3 * n:
            t = np.linspace(0, np.pi / 2, n)[:, None]
            x = np.concatenate([x[n:-n], x[-n:] * np.cos(t) + x[:n] * np.sin(t)])
    else:
        sopra = np.where(np.abs(x).max(axis=1) > 10 ** (-50 / 20))[0]
        if len(sopra):
            x = x[max(0, sopra[0] - int(0.005 * SR)):min(len(x), sopra[-1] + int(0.05 * SR))].copy()
        f = min(len(x), int(0.01 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x * (0.5 / max(1e-9, float(np.abs(x).max()))) * 10 ** (v["guadagno_db"] / 20)


def principale(manifesto, sorgenti, uscita):
    fatti = {}
    os.makedirs(uscita, exist_ok=True)
    for v in json.load(open(manifesto, encoding="utf-8")):
        if "monta" in v:
            pezzi = [(fatti[n], int(round(t * SR))) for n, t in v["monta"]]
            x = np.zeros((max(len(p) + t for p, t in pezzi), pezzi[0][0].shape[1]))
            for p, t in pezzi:
                x[t:t + len(p)] += p
        else:
            x = suono(v, a_48k(*leggi(os.path.join(sorgenti, v["sorgente"] + ".wav"))))
        fatti[v["nome"]] = x
        scrivi(os.path.join(uscita, v["nome"] + ".wav"), x)
        print(f"{v['nome']}: {len(x) / SR:.2f} s, picco {np.abs(x).max():.3f}")


if __name__ == "__main__":
    principale(*sys.argv[1:4])
