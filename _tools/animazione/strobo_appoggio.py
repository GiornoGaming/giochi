# Foglio "strobo" di una clip con root motion: vista di lato, figura a bastoncini ogni N fotogrammi e traccia dei
# piedi fotogramma per fotogramma, con il terreno. Un piede ben piantato lascia un grappolo di punti fermo; un piede
# che pattina lascia una striscia. Mette affiancate la clip sorgente e quella retargetata.
#
# Ingresso: JSON {clip: {"fonte": [fotogramma...], "guardiano": [...]}}, ogni fotogramma {osso: [x, y, z]} in spazio
# componente (root motion compreso), come lo scrive Faro/07_progetti/unreal/gasp/esporta_pose.py.
#
# Uso:  python strobo_appoggio.py <pose.json> <cartella_uscita> [--ogni 5] [--soglia 2]
import argparse
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

SEGMENTI = [("pelvis", "spine_03"), ("spine_03", "spine_05"), ("spine_05", "neck_01"), ("neck_01", "head"),
            ("spine_05", "clavicle_l"), ("clavicle_l", "upperarm_l"), ("upperarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l"),
            ("spine_05", "clavicle_r"), ("clavicle_r", "upperarm_r"), ("upperarm_r", "lowerarm_r"), ("lowerarm_r", "hand_r"),
            ("pelvis", "thigh_l"), ("thigh_l", "calf_l"), ("calf_l", "foot_l"), ("foot_l", "ball_l"),
            ("pelvis", "thigh_r"), ("thigh_r", "calf_r"), ("calf_r", "foot_r"), ("foot_r", "ball_r")]
COLORE = {"l": "#1f77b4", "r": "#d62728"}


def asse_marcia(fr):
    a, b = fr[0]["root"], fr[-1]["root"]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 5:                      # clip sul posto: si usa l'asse avanti del personaggio (y dei MetaHuman/UEFN)
        return (0.0, 1.0)
    return (dx / L, dy / L)


def font(dim):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, dim)
    return ImageFont.load_default()


def pannello(fr, titolo, ogni, soglia, scala=2.0, alto=470):
    d = asse_marcia(fr)
    X = lambda p: p[0] * d[0] + p[1] * d[1]
    n = len(fr)
    xs = [X(f[o]) for f in fr for o in ("root", "ball_l", "ball_r", "head")]
    x0 = min(xs) - 30
    largo = int((max(xs) + 30 - x0) * scala)
    im = Image.new("RGB", (max(largo, 900), alto), "white")
    g = ImageDraw.Draw(im, "RGBA")
    terra_y = alto - 40
    P = lambda p: ((X(p) - x0) * scala, terra_y - p[2] * scala)
    for x in range(0, im.width, int(50 * scala)):
        g.line([(x, 60), (x, terra_y)], fill=(0, 0, 0, 18))
    g.line([(0, terra_y), (im.width, terra_y)], fill=(110, 160, 60, 255), width=3)
    rgb = {"l": (31, 119, 180), "r": (214, 39, 40), "c": (85, 85, 85)}
    for i in range(0, n, ogni):
        a = int(40 + 215 * i / max(n - 1, 1))
        for s, e in SEGMENTI:
            lato = e[-1] if e[-1] in "lr" and e not in ("neck_01",) else "c"
            g.line([P(fr[i][s]), P(fr[i][e])], fill=rgb[lato] + (a,), width=2)
    testo = []
    for lato in "lr":
        b = [f["ball_" + lato] for f in fr]
        zmin = min(p[2] for p in b)
        terra = set(i for i in range(n) if b[i][2] < zmin + soglia)
        for i in range(n):
            x, y = P(b[i])
            r = 4 if i in terra else 2
            g.rectangle([x - r, y - r, x + r, y + r], fill=rgb[lato] + ((255,) if i in terra else (90,)))
        v = sorted(abs(X(b[i]) - X(b[i - 1])) * 30 for i in terra if i - 1 in terra)
        if v:
            testo.append(f"piede {lato}: scivola {v[len(v) // 2]:.1f} cm/s in appoggio (mediana)")
    g.text((10, 8), titolo, fill="black", font=font(20))
    g.text((10, 34), " | ".join(testo) + "   - quadrati pieni = piede a terra, griglia 50 cm", fill=(60, 60, 60), font=font(16))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pose")
    ap.add_argument("uscita")
    ap.add_argument("--ogni", type=int, default=5)
    ap.add_argument("--soglia", type=float, default=2.0)
    a = ap.parse_args()
    dati = json.load(open(a.pose, encoding="utf-8"))
    os.makedirs(a.uscita, exist_ok=True)
    for clip, lati in dati.items():
        pan = [pannello(fr, f"{clip} - {chi} ({len(fr)} fotogrammi, figura ogni {a.ogni})", a.ogni, a.soglia)
               for chi, fr in lati.items()]
        f = Image.new("RGB", (max(p.width for p in pan), sum(p.height for p in pan)), "white")
        y = 0
        for p in pan:
            f.paste(p, (0, y)); y += p.height
        f.save(os.path.join(a.uscita, f"strobo_{clip}.png"))
        print("scritto", clip, f.size)


if __name__ == "__main__":
    main()
