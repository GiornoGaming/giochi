"""ESEMPIO: robot di manutenzione (ProvaRobot, 2026-12-20). Si legge per capire come si scrive un crea.py; il nuovo asset ha le sue forme.
Misure in px delle immagini portate a 1932x1932: x e y da robot_tavola_fronte_it02, profondita' da robot_tavola_lato_it02,
forme da robot_concept_it01. Asse x=966. Terra y=1785 e non 1815: la tavola di fronte vede i piedi dall'alto.
Il robot guarda -Y; _L = +X (destra dell'immagine di fronte).

PARTE        FORMA VISTA NEL CONCEPT                                                   STRUMENTO
testa        pagnotta: in alto raggi grandi (88), in basso 36, bombata verso i lati     sezioni lungo x
fianchi      tassello petrolio di 28 px con bordo tondo, dentro un gradino crema        sezioni che rientrano
visiera      anello a capsula con sezione tonda che sporge di 12; vetro incassato       giri di capsula
antenna      mezza sfera, asta che piega indietro, pallina                              torniti e tubo
busto        arco in alto (raggio 135), dritto sotto; fianchi petrolio di 40 px         sezioni lungo x
sportello    arco con tacca a trapezio, pannello in una tasca vera                      tasca (make_cutter) + lastra
viti         disco bombato con taglio a 45 gradi, speculare                             tornito + taglio
fascia       lastra piu' larga del busto, angoli verticali tondi                        prisma
spalla       flangia conica, perno, TAMBURO inclinato di 10 gradi, calotta arancio      torniti
gomito/ginocchio  disco sferico con FASCIA centrale incassata, asse orizzontale         tornito su asse laterale
avambraccio  anello petrolio, cilindro crema, TRONCO DI CONO arancio, cono d'acciaio    torniti, 5 gradi in avanti
mano         blocco che si allarga, pollice a uncino, DUE dita con nocche               sezioni, spazzate
bacino       tamburo orizzontale raggio 96, flange, colletti, sfere                     torniti
coscia       TUBO VUOTO tagliato di sbieco (alto fuori, basso dentro)                   giri con quota sul piano
ginocchiera  guscio sottile attorno allo stinco, stretto in alto, piegato in avanti     griglia angolo x quota
piede        cuneo lungo 275, puntale che lo avvolge davanti; punta in fuori di 8       prismi
"""
HD, BD = 155, 165            # mezza profondita' di testa e busto
CREMA, PETR, ARAN, ACC, VETRO, OCCHI = (MAT[k] for k in ("Crema", "Petrolio", "Arancio", "Acciaio", "Visiera", "Occhi"))

def testa():
    guscio("testa", HD, 259, 561, 88, 36, simm([(50, 0), (90, 3.5), (122, 10), (146, 19), (162, 28), (171, 35)]), .16, CREMA, micro=3, ka=.72)
    for n, s in (("L", 1), ("R", -1)):
        guscio("testa_fianco_" + n, HD - 31, 293, 553, 84, 34, [(s * x, d) for x, d in ((160, 0), (171, 0), (174.5, 2.5), (181, 9), (188, 20), (194, 35), (198, 54))], .5, PETR, micro=2, bande=(1,))
    def caps(w, r, av, n=nn(10, 9)):
        return [P(sx * (w - r) + r * cos(t), av, 395 - r * sin(t)) for sx, base in ((1, -pi / 2), (-1, pi / 2)) for t in [base + pi * k / n for k in range(n + 1)]]
    giri("visiera", [caps(150 - d, 57 - d, av) for d, av in ((0, 128), (0, 160), (2, 164.5), (5, 167), (8.5, 167), (11.5, 164.5), (14, 159), (14, 128))], PETR, chiuso=True, micro=1, usura=False)
    giri("vetro", [caps(150 - d, 57 - d, av) for d, av in ((12, 140), (12, 156.5), (24, 158.5))], VETRO, micro=1)
    for n, s in (("L", 1), ("R", -1)):
        tornio("occhio_" + n, [(21.5, 0), (21.5, 2.5), (18, 4), (0, 4.6)], P(s * 82.5, 157, 396), AV, OCCHI, micro=.5)
    tornio("antenna_base", [(38, -8)] + [(38 * cos(a), 35 * sin(a)) for a in [pi / 2 * k / nn(6) for k in range(nn(6))]] + [(0, 35)], P(0, 0, 261), SU, ARAN, micro=1)
    pts = [(0, 0), (1, 20), (4, 42), (10, 64), (19, 84)]; R = []
    for i, (d, h) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, 4)]; t = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized(); l = Vector((t.z, 0, -t.x)); c = P(d, -d * .5, 230 - h)
        R.append([c + (l * cos(q) + AV * sin(q)) * 8 for q in [2 * pi * k / lati(10) for k in range(lati(10))]])
    giri("antenna_asta", R, ACC, micro=.8)
    tornio("antenna_palla", [(0, -24)] + [(24 * cos(a), 24 * sin(a)) for a in [-pi / 2 + pi * k / nn(10) for k in range(1, nn(10))]] + [(0, 24)], P(22, -11, 132), SU, ACC, seg=20)
    tornio("collo", cil(55, 552, 604, 2, 2), P(0, 0, 0) , -SU, ACC)
    tornio("collare", cil(92, 598, 642, 9, 4), P(0, 0, 0), -SU, ARAN, seg=32)

def busto():
    ob = guscio("busto", BD, 620, 1054, 135, 0, simm([(110, 0), (140, 2.5), (165, 7), (183, 13), (193, 18), (196, 21)]), 0, CREMA, n=9, micro=3, bande=(0, 10))
    arco = lambda g, n=8: smussa([(-119 - g, 1062, 0), (-119 - g, 785 - g, 62 + g), (119 + g, 785 - g, 62 + g), (119 + g, 1062, 0)], n)
    t = giri("taglio_sportello", [[P(x, a, y) for x, y in arco(4.5)] for a in (BD - 10, BD + 30)], CREMA)
    for q in t.data.attributes['isola'].data: q.value += 50      # la tasca ha isole sue
    t.modifiers.clear(); HS.as_cutter(t, ob); HS.add_boolean(ob, t)
    porta = smussa([(-119, 1052, 0), (-119, 785, 62), (-50, 785, 4), (-38, 809, 7), (38, 809, 7), (50, 785, 4), (119, 785, 62), (119, 1052, 0)], 6)
    giri("sportello", [[P(x, a, y) for x, y in porta] for a in (BD - 11, BD + 4)], CREMA, micro=3, usura=True)
    for n, s in (("L", 1), ("R", -1)):
        guscio("busto_fianco_" + n, BD - 24, 640, 1051, 124, 0, [(s * x, d) for x, d in ((184, 0), (197, 0), (200.5, 2.5), (210, 9), (220, 19), (229, 34), (236, 54))], 0, PETR, n=9, micro=2, bande=(1,))
        v = tornio("vite_" + n, [(19.5, -8), (19.5, 4.5), (17, 7.5)], P(s * 160, BD - 5, 1010), AV, ACC, micro=.5)
        c = HS.make_cutter(v, "BOX", (46 * S, 12 * S, 5 * S), P(s * 160, BD + 6, 1010) * S, rotation_deg=(0, -45 * s, 0), name="taglio_vite_" + n); c.data.materials.append(ACC)
    pianta = smussa([(-236, -160, 28), (236, -160, 28), (236, 168, 24), (-236, 168, 24)], 5)
    giri("fascia", [[P(x * k, a * k, y) for x, a in pianta] for k, y in ((.985, 1047), (1, 1053), (1, 1113), (.987, 1121), (.96, 1125))], PETR, micro=1.2, usura=False, bande=(0, 2))

# ---------- braccia
def braccio(n, s):
    T = math.radians(9.8); giu = Vector((s * sin(T), 0, -cos(T))); fuori = Vector((s * cos(T), 0, sin(T))); E = P(s * 374, 0, 1028)
    o = P(0, 0, 765); x = X * s
    tornio("flangia_spalla_" + n, smussa([(78, 225, 0), (78, 237, 4), (67, 257, 6), (30, 257, 0)], 3, False), o, x, ACC)
    tornio("perno_spalla_" + n, [(35, 250), (35, 300)], o, x, ACC)
    D = P(s * 322, 0, 757); tornio("tamburo_" + n, smussa([(40, -41, 0), (78, -41, 10), (78, 41, 9), (40, 41, 0)], 3, False), D, fuori, PETR, seg=32, micro=1.5, usura=False, bande=(2, 7) if D >= 1 else (2, 5))
    tornio("calotta_" + n, [(60, 34), (60, 42)] + [(60 * cos(a), 42 + 33 * sin(a)) for a in [pi / 2 * k / nn(7) for k in range(1, nn(7))]] + [(0, 75)], D, fuori, ARAN, micro=1.5)
    tornio("perno_braccio_" + n, [(31, -206), (31, -175)], E, giu, ACC)
    tornio("braccio_" + n, cil(46, -186, -44, 13, 13), E, giu, CREMA)
    tornio("collo_gomito_" + n, [(34, -50), (34, -37), (25, -26)], E, giu, ACC)
    giunto("gomito_" + n, E, fuori, 51.5, 21, 42.5, ACC)
    q = Matrix.Rotation(math.radians(-5) * 1, 3, "X"); g2 = (q @ giu).normalized(); a2 = g2.cross(fuori).normalized() * 1
    if a2.dot(AV) < 0: a2 = -a2
    tornio("anello_avambraccio_" + n, cil(58, 34, 56, 9, 2), E, g2, PETR, seg=28, usura=False, bande=(2,) if D >= 1 else (1,))
    tornio("avambraccio_" + n, cil(56.5, 53, 216, 2, 2), E, g2, CREMA, seg=28)
    tornio("polsino_" + n, smussa([(30, 213, 0), (58, 213, 4), (58, 224, 6), (41, 268, 5), (20, 268, 0)], 3, False), E, g2, ARAN, seg=28, micro=1.5, usura=False, bande=(2, 9) if D >= 1 else (2, 7))
    tornio("polso_" + n, [(32, 262), (30, 269), (19, 284), (19, 292)], E, g2, ACC)
    def anello(t, l, w, dp): return [E + g2 * t + fuori * (l + a * w) + a2 * (b * dp) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    giri("mano_" + n, [anello(281, 0, 18, 36), anello(303, 3, 22.5, 40), anello(336, 7, 25, 43.5), anello(373, 10, 25.5, 46)], PETR, micro=4)
    # coordinate della tavola -> terna della mano (t lungo il braccio, l verso fuori)
    def tl(px, py): d = P(s * (px - CX), 0, py) - E; return d.dot(giu), d.dot(fuori)
    def via(pp): return [(*tl(a, b), w) for a, b, w in pp]
    giri("base_pollice_" + n, [[E + g2 * t + fuori * l + a2 * d for t, d in ((310, -14), (345, -14), (345, 14), (310, 14))] for l in (-22, -11)], ACC, micro=2)
    spazza("pollice_" + n, via([(1378, 1346, 29), (1355, 1351, 29), (1337, 1367, 30), (1326, 1390, 30), (1325, 1413, 29), (1331, 1435, 27)]), E, g2, fuori, 14, ACC, micro=3)
    for m, dd in (("A", -23), ("B", 23)):
        t, l = tl(1416, 1400); c = E + g2 * t + fuori * l + a2 * dd
        tornio(f"nocca_{m}_{n}", cil(17, -18.5, 18.5, 3, 3), c, a2, ACC, seg=20, micro=1.5)
        spazza(f"dito_{m}_{n}", via([(1416, 1400, 29), (1416, 1428, 30), (1407, 1456, 30), (1388, 1485, 28)]), E + a2 * dd, g2, fuori, 15.5, ACC, micro=3)

# ---------- gambe
def gamba(n, s):
    x = X * s; o = P(0, 0, 1185)
    tornio("flangia_anca_" + n, cil(45, 90, 115, 2, 7), o, x, ACC); tornio("perno_anca_" + n, [(24, 108), (24, 135)], o, x, ACC)
    A = P(s * 163, 0, 1183); tornio("anca_" + n, [(0, -47)] + [(47 * cos(a), 47 * sin(a)) for a in [-pi / 2 + pi * k / nn(12) for k in range(1, nn(12))]] + [(0, 47)], A, x, ACC)
    cx = lambda y: 171 - (y - 1166) * 5 / 200          # asse della coscia, appena inclinato
    taglio = lambda px: 1205 - (px - 170) * 80 / 102   # quota del taglio: alto fuori, basso dentro
    def giro(r, y=None, dy=0):
        g = []
        for k in range(lati(28)):
            a = 2 * pi * k / lati(28); px = r * cos(a); q = y if y else taglio(171 + px) + dy; g.append(P(s * (cx(q) + px), r * sin(a), q))
        return g
    giri("coscia_" + n, [giro(38, 1264), giro(38.5, None, 5), giro(41, None, 0), giro(47.5, None, 0), giro(50.5, None, 4), giro(50.5, 1354), giro(47, 1364), giro(39, 1370)], CREMA, micro=.9)
    K = P(s * 163, 0, 1411); tornio("collo_ginocchio_" + n, [(35, 1362), (35, 1372), (25, 1388)], P(s * 166, 0, 0), -SU, ACC)
    giunto("ginocchio_" + n, K, x, 50, 19, 41, ACC)
    G = P(s * 162.5, 0, 0); tornio("stinco_" + n, smussa([(30, 1452, 0), (42, 1452, 4), (58.5, 1474, 14), (58.5, 1627, 1), (40, 1627, 0)], 4, False), G, -SU, PETR, seg=28, micro=1.5)
    tornio("cavigliera_" + n, smussa([(40, 1629, 0), (58.5, 1629, 2), (58.5, 1659, 17), (30, 1659, 0)], 5, False), G, -SU, ARAN, seg=28, micro=1.5)
    tornio("caviglia_" + n, [(35, 1652), (35, 1682)], G, -SU, ACC)
    # ginocchiera: righe (quota, mezzo angolo in gradi, raggio davanti); gira in fuori con il piede
    R = math.radians(8) * s; av = Vector((sin(R), -cos(R), 0)); la = Vector((cos(R), sin(R), 0))
    righe = [(1399, 24, 64), (1401, 31, 68), (1406, 36.5, 71.5), (1415, 40.5, 73), (1430, 44.5, 72.5), (1448, 49, 70), (1466, 54, 67), (1480, 57.5, 65), (1488, 57, 64), (1492, 52, 63.5)]; m = nn(14); v = []
    if D < 1: righe = [righe[i] for i in (0, 2, 3, 5, 7, 9)]
    for sp in (0, 1):
        for y, th, r in righe:
            for k in range(m + 1):
                a = math.radians(th) * (2 * k / m - 1); rr = r + 2 if not sp else 50 + (r - 63) * .9
                v.append(G - SU * y + la * (rr * sin(a) * .97) + av * (rr * cos(a)))
    N = m + 1; H = len(righe); f = []
    for sp in (0, 1):
        for j in range(H - 1):
            for k in range(m): q = sp * H * N + j * N + k; f.append((q, q + 1, q + N + 1, q + N))
    bordo = [k for k in range(N)] + [j * N + m for j in range(1, H)] + [(H - 1) * N + k for k in range(m - 1, -1, -1)] + [j * N for j in range(H - 2, 0, -1)]
    f += [(a, b, b + H * N, a + H * N) for a, b in zip(bordo, bordo[1:] + bordo[:1])]
    nf = (H - 1) * m; nb = len(bordo); iso = [(1, 0)] * nf + [(2, 0)] * nf + [(3, 1 if i == nb // 2 else 2 if i == nb // 2 - 1 else 0) for i in range(nb)]
    oggetto("ginocchiera_" + n, v, f, ARAN, micro=2.4, seg=2, ang=40, isole=iso)
    # piede: terna girata di 8 gradi in fuori
    F = P(s * 165, 0, Y0)
    def prisma(nome, y0, y1, ya, dietro, davanti, w, rd, **k):     # pianta con angoli tondi davanti, piano alto inclinato fino a ya
        pi_ = smussa([(dietro, -w, 4), (davanti, -w, rd), (davanti, w, rd), (dietro, w, 4)], 3); q = lambda a: y0 + (ya - y0) * (a - dietro) / (davanti - dietro)
        giri(nome, [[F + av * a + la * b + SU * (Y0 - y) for a, b, y in [(a * g + (1 - g) * 40, b * g, q(a) + z if z is not None else y1) for a, b in pi_]] for g, z in ((.95, 0), (.984, 3), (1, 10), (1, None))], PETR, usura=False, bande=(0, 1), **k)
    prisma("piede_" + n, 1672, 1788, 1689, -100, 168, 66, 12, micro=.8)
    prisma("puntale_" + n, 1732, 1790, 1734, 58, 182, 77, 18, micro=.8)

def bacino(): tornio("bacino", cil(96, -96, 96, 6, 6), P(0, 0, 1150), X, PETR, seg=36, micro=2)

def tutto():
    testa(); busto(); bacino()
    for n, s in (("L", 1), ("R", -1)): braccio(n, s); gamba(n, s)
    # imperfezioni misurate (regola 19): piccole rotazioni cotte nella mesh
    ruota([o.name for o in bpy.data.objects if o.name.startswith(("testa", "visiera", "vetro", "occhio", "antenna"))], 1.2, "Z", P(0, 0, 580))
    ruota(["ginocchiera_L"], 1.2, "Y", P(163, 0, 1450)); ruota(["ginocchiera_R"], .9, "Y", P(-163, 0, 1450))
    ruota(["piede_R", "puntale_R"], -1.8, "Z", P(-165, 0, 1700)); ruota(["fascia"], .25, "Y", P(0, 0, 1090))
