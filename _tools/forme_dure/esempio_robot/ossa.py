"""ESEMPIO: scheletro del robot. Nomi delle ossa = manichino di Unreal, testa di ogni osso al centro dello snodo modellato.
CENTRO e SIN (lato sinistro, il destro si specchia): (osso, testa, coda, padre). P qui da' metri.
REGOLE: (inizio del nome del pezzo, osso); vince la prima. _L e _R del pezzo scelgono il lato.
POSE: {posa: {osso: [(asse del mondo, gradi)]}}; X fianco, Y avanti-indietro, Z verticale."""
T = math.radians(9.8); giu = Vector((math.sin(T), 0, -math.cos(T))); q5 = Matrix.Rotation(math.radians(-5), 3, "X"); E = P(374, 0, 1028); g2 = (q5 @ giu).normalized(); POLSO = E + g2 * 281 * S
CENTRO = [("root", (0, 0, 0), (0, .15, 0), None), ("pelvis", P(0, 0, 1150), P(0, 0, 1110), "root"), ("spine_01", P(0, 0, 1110), P(0, 0, 1040), "pelvis"), ("spine_02", P(0, 0, 1040), P(0, 0, 930), "spine_01"),
    ("spine_03", P(0, 0, 930), P(0, 0, 630), "spine_02"), ("neck_01", P(0, 0, 630), P(0, 0, 578), "spine_03"), ("head", P(0, 0, 578), P(0, 0, 262), "neck_01")]
SIN = [("clavicle", P(110, 0, 765), P(322, 0, 757), "spine_03"), ("upperarm", P(322, 0, 757), E, "clavicle_l"), ("lowerarm", E, POLSO, "upperarm_l"), ("hand", POLSO, POLSO + g2 * 110 * S, "lowerarm_l"),
    ("thigh", P(163, 0, 1183), P(163, 0, 1411), "pelvis"), ("calf", P(163, 0, 1411), P(163, 0, 1667), "thigh_l"), ("foot", P(163, 0, 1667), P(176, 90, 1770), "calf_l"), ("ball", P(176, 90, 1770), P(188, 175, 1770), "foot_l")]
REGOLE = [(("testa", "visiera", "vetro", "occhio", "antenna"), "head"), (("collo_gomito", "perno_braccio", "braccio", "tamburo", "calotta"), "upperarm"), (("collo_ginocchio", "coscia", "anca"), "thigh"), (("collo",), "neck_01"),
    (("collare", "busto", "sportello", "vite", "fascia", "flangia_spalla"), "spine_03"), (("perno_spalla",), "clavicle"), (("bacino", "flangia_anca", "perno_anca"), "pelvis"),
    (("gomito", "anello_avambraccio", "avambraccio", "polsino", "polso"), "lowerarm"), (("mano", "base_pollice", "pollice", "nocca", "dito"), "hand"),
    (("ginocchio", "ginocchiera", "stinco", "cavigliera", "caviglia"), "calf"), (("piede", "puntale"), "foot")]
X, Y, Z = "X", "Y", "Z"
POSE = {"riposo": {}, "braccia_90": {"upperarm_l": [(Y, -80)], "upperarm_r": [(Y, 80)]}, "gomito_90": {"lowerarm_l": [(X, -90)], "lowerarm_r": [(X, -90)]}, "braccia_avanti": {"upperarm_l": [(X, -60)], "upperarm_r": [(X, -60)]},
    "gamba_alzata": {"thigh_l": [(X, -60)], "calf_l": [(X, 60)]}, "ginocchio_90": {"calf_l": [(X, 90)]}, "testa_60": {"head": [(Z, 60)]}, "testa_su_giu": {"head": [(X, 18)]}, "busto_avanti": {"spine_01": [(X, 10)], "spine_02": [(X, 8)]}, "busto_fianco": {"spine_01": [(Y, 5)]},
    "passo": {"thigh_l": [(X, -30)], "calf_l": [(X, 12)], "thigh_r": [(X, 25)], "calf_r": [(X, 25)], "foot_r": [(X, 15)], "upperarm_l": [(X, 25)], "lowerarm_l": [(X, -20)], "upperarm_r": [(X, -25)], "lowerarm_r": [(X, -30)], "spine_02": [(Z, 5)]},
    "seduto": {"thigh_l": [(X, -85)], "calf_l": [(X, 85)], "thigh_r": [(X, -85)], "calf_r": [(X, 85)]}}
