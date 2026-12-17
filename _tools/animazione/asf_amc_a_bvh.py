# Converte il mocap CMU (scheletro .asf + clip .amc, formato Acclaim) in .bvh, che Blender importa senza add-on.
#
# Uso:  python asf_amc_a_bvh.py <scheletro.asf> <clip.amc> [<clip.amc> ...] [--uscita <cartella>] [--fps 30]
# Esce un .bvh accanto a ogni .amc (o nella cartella --uscita), in metri, asse Y in alto come l'originale.
#
# Parallelo VFX: e' una conversione di formato del mocap grezzo, come passare un .c3d a .fbx prima di pulirlo.
# Come funziona l'Acclaim: ogni osso ha una direzione e una lunghezza nello spazio del mondo (posa di riposo) e
# un sistema di assi suo ("axis", angoli di Eulero XYZ). La rotazione letta nel .amc vale in quel sistema di assi:
# nello spazio del mondo diventa C * M * C^-1 (C = assi dell'osso, M = rotazione del fotogramma). Il .bvh vuole
# proprio la rotazione locale con la posa di riposo allineata al mondo, quindi basta scriverla come Eulero ZYX.
import argparse
import math
import os
import re

import numpy as np

CM_PER_UNITA_CMU = 2.54 / 0.45      # :units length 0.45 -> unita' in pollici / 0.45 (documentazione CMU)


def rot(asse, gradi):
    a = math.radians(gradi)
    c, s = math.cos(a), math.sin(a)
    if asse == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if asse == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def eulero(angoli, ordine="XYZ"):
    """Rotazione da angoli in gradi applicati nell'ordine dato su assi fissi (prima X, poi Y, poi Z): R = Rz Ry Rx."""
    r = np.eye(3)
    for asse, g in zip(ordine.lower(), angoli):
        r = rot(asse, g) @ r
    return r


def zyx(r):
    """Angoli (z, y, x) in gradi tali che r = Rz Ry Rx: l'ordine dei canali 'Zrotation Yrotation Xrotation' del bvh."""
    sy = -r[2, 0]
    sy = max(-1.0, min(1.0, sy))
    y = math.asin(sy)
    if abs(sy) < 0.999999:
        x = math.atan2(r[2, 1], r[2, 2])
        z = math.atan2(r[1, 0], r[0, 0])
    else:                                            # blocco cardanico: si mette tutto su z
        x = 0.0
        z = math.atan2(-r[0, 1], r[1, 1])
    return math.degrees(z), math.degrees(y), math.degrees(x)


def leggi_asf(percorso):
    testo = open(percorso, encoding="latin-1").read()
    ossa = {"root": {"dir": np.zeros(3), "lun": 0.0, "C": np.eye(3), "dof": ["tx", "ty", "tz", "rx", "ry", "rz"]}}
    radice = re.search(r":root(.*?):bonedata", testo, re.S).group(1)
    m = re.search(r"orientation\s+([-\d.e+]+)\s+([-\d.e+]+)\s+([-\d.e+]+)", radice)
    ordine_assi = re.search(r"axis\s+(\w+)", radice).group(1)
    ossa["root"]["C"] = eulero([float(v) for v in m.groups()], ordine_assi)
    for blocco in re.findall(r"begin(.*?)end", testo.split(":bonedata")[1].split(":hierarchy")[0], re.S):
        nome = re.search(r"name\s+(\S+)", blocco).group(1)
        d = np.array([float(v) for v in re.search(r"direction\s+(\S+)\s+(\S+)\s+(\S+)", blocco).groups()])
        lun = float(re.search(r"length\s+(\S+)", blocco).group(1))
        ax = re.search(r"axis\s+(\S+)\s+(\S+)\s+(\S+)\s+(\w+)", blocco).groups()
        dof = re.search(r"dof\s+([^\n]+)", blocco)
        ossa[nome] = {"dir": d, "lun": lun, "C": eulero([float(v) for v in ax[:3]], ax[3]),
                      "dof": dof.group(1).split() if dof else []}
    figli = {n: [] for n in ossa}
    gerarchia = re.search(r":hierarchy\s*begin(.*?)end", testo, re.S).group(1)
    for riga in gerarchia.strip().splitlines():
        parti = riga.split()
        if parti:
            figli[parti[0]].extend(parti[1:])
    return ossa, figli


def leggi_amc(percorso):
    fotogrammi, attuale = [], None
    for riga in open(percorso, encoding="latin-1"):
        riga = riga.strip()
        if not riga or riga[0] in "#:":
            continue
        if riga.isdigit():
            attuale = {}
            fotogrammi.append(attuale)
        elif attuale is not None:
            parti = riga.split()
            attuale[parti[0]] = [float(v) for v in parti[1:]]
    return fotogrammi


def scrivi_bvh(ossa, figli, fotogrammi, uscita, fps_origine=120, fps=30):
    scala = CM_PER_UNITA_CMU / 100.0                 # metri
    ordine = []

    def giunto(nome, padre, livello, righe):
        ordine.append(nome)
        tab = "  " * livello
        off = np.zeros(3) if padre is None else ossa[padre]["dir"] * ossa[padre]["lun"] * scala
        testa = "ROOT" if padre is None else "JOINT"
        righe.append(f"{tab}{testa} {nome}")
        righe.append(f"{tab}{{")
        righe.append(f"{tab}  OFFSET {off[0]:.6f} {off[1]:.6f} {off[2]:.6f}")
        canali = "6 Xposition Yposition Zposition" if padre is None else "3"
        righe.append(f"{tab}  CHANNELS {canali} Zrotation Yrotation Xrotation")
        if figli[nome]:
            for f in figli[nome]:
                giunto(f, nome, livello + 1, righe)
        else:
            fine = ossa[nome]["dir"] * ossa[nome]["lun"] * scala
            righe.append(f"{tab}  End Site")
            righe.append(f"{tab}  {{")
            righe.append(f"{tab}    OFFSET {fine[0]:.6f} {fine[1]:.6f} {fine[2]:.6f}")
            righe.append(f"{tab}  }}")
        righe.append(f"{tab}}}")

    # Il bacino a riposo va messo alla sua altezza vera: se resta a 0 (come nell'asf) i retargeter scalano la sua
    # traslazione per altezza_bersaglio / altezza_sorgente e il personaggio vola. Si usa l'altezza del primo fotogramma.
    altezza = fotogrammi[0].get("root", [0, 0, 0])[1] * scala
    righe = ["HIERARCHY"]
    giunto("root", None, 0, righe)
    righe[3] = f"  OFFSET 0.000000 {altezza:.6f} 0.000000"
    passo = max(1, round(fps_origine / fps))
    scelti = fotogrammi[::passo]
    righe += ["MOTION", f"Frames: {len(scelti)}", f"Frame Time: {passo / fps_origine:.6f}"]
    for fr in scelti:
        valori = []
        for nome in ordine:
            o = ossa[nome]
            dati = dict(zip(o["dof"], fr.get(nome, [])))
            m = eulero([dati.get("rx", 0.0), dati.get("ry", 0.0), dati.get("rz", 0.0)], "XYZ")
            r = o["C"] @ m @ o["C"].T
            if nome == "root":
                valori += [dati.get("tx", 0.0) * scala, dati.get("ty", 0.0) * scala - altezza, dati.get("tz", 0.0) * scala]
            valori += zyx(r)
        righe.append(" ".join(f"{v:.5f}" for v in valori))
    with open(uscita, "w", encoding="ascii") as f:
        f.write("\n".join(righe) + "\n")
    return len(scelti)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("asf")
    p.add_argument("amc", nargs="+")
    p.add_argument("--uscita")
    p.add_argument("--fps", type=int, default=30)
    a = p.parse_args()
    ossa, figli = leggi_asf(a.asf)
    for amc in a.amc:
        nome = os.path.splitext(os.path.basename(amc))[0] + ".bvh"
        uscita = os.path.join(a.uscita or os.path.dirname(amc), nome)
        n = scrivi_bvh(ossa, figli, leggi_amc(amc), uscita, fps=a.fps)
        print(f"{uscita}: {n} fotogrammi a {a.fps} fps")


if __name__ == "__main__":
    main()
