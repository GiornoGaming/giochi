"""Pulizia di una mesh uscita da un generatore 3D (Tripo, Meshy...) per il motore di gioco.

ATTENZIONE: questo script TRIANGOLA (passo 3). Si usa solo per oggetti rigidi e per le alte da cui si cuoce.
Mai come base di un personaggio o di un modello da animare: quelli restano a quad (regola 20 di CLAUDE.md).

Passi:
  1. buchi e geometria non-manifold: tolte le facce rotte, richiusi i bordi aperti, pezzi minuscoli eliminati;
  2. grinze: filtro bilaterale sulle normali delle facce (denoise delle scansioni, Sun et al. 2007), che spiana il
     rumore e tiene gli spigoli netti; poi i vertici si riadattano alle normali filtrate;
  3. dissolve limitato delle facce complanari e nuova triangolazione (meno triangoli, mosaico pulito);
  4. pieghe a ventaglio e compenetrazioni rimaste: smooth locale.
Restituisce un dizionario con i conteggi prima e dopo (il controllo del passaggio).

Uso nel Blender aperto:  exec(compile(open(p).read(), p, "exec"), {"OGGETTO": "nome", "ANGOLO_SPIGOLO": 30})
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def misura(bm):
    bm.faces.ensure_lookup_table()
    t = BVHTree.FromBMesh(bm)
    inters = set()
    for a, b in t.overlap(t):
        if a != b and not (set(bm.faces[a].verts) & set(bm.faces[b].verts)):
            inters.update((a, b))
    seen, pezzi = set(), 0
    for v in bm.verts:
        if v in seen:
            continue
        pezzi += 1
        st = [v]
        seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen:
                    seen.add(y)
                    st.append(y)
    return {
        "triangoli": sum(len(f.verts) - 2 for f in bm.faces),
        "bordi_aperti": sum(1 for e in bm.edges if e.is_boundary),
        "non_manifold": sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
        + sum(1 for v in bm.verts if not v.is_manifold),
        "pezzi": pezzi,
        "facce_compenetrate": len(inters),
        "pieghe_ripiegate": sum(1 for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(150)),
    }, inters


def ripara(bm, min_pezzo=200):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for _ in range(4):
        rotte = {f for e in bm.edges if not e.is_manifold and not e.is_boundary for f in e.link_faces}
        rotte |= {f for v in bm.verts if not v.is_manifold for f in v.link_faces}
        if not rotte:
            break
        bmesh.ops.delete(bm, geom=list(rotte), context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=200)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=200)
    # pezzi minuscoli (schegge interne)
    seen = set()
    for v in list(bm.verts):
        if v in seen or not v.is_valid:
            continue
        st, comp = [v], [v]
        seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen:
                    seen.add(y)
                    st.append(y)
                    comp.append(y)
        if len(comp) < min_pezzo:
            bmesh.ops.delete(bm, geom=comp, context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def denoise(bm, iter_normali=10, iter_vertici=20, sigma_n=0.35):
    """Filtro bilaterale sulle normali delle facce + aggiornamento dei vertici."""
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    V = np.array([v.co[:] for v in bm.verts])
    # facce vicine = che condividono un vertice
    nv = len(V)
    fi = np.repeat(np.arange(len(F)), 3)
    vi = F.ravel()
    ordine = np.argsort(vi, kind="stable")
    vi_s, fi_s = vi[ordine], fi[ordine]
    inizio = np.searchsorted(vi_s, np.arange(nv))
    fine = np.searchsorted(vi_s, np.arange(nv), side="right")
    A, B = [], []
    for v in range(nv):
        fs = fi_s[inizio[v]:fine[v]]
        if len(fs) > 1:
            a, b = np.meshgrid(fs, fs)
            m = a != b
            A.append(a[m])
            B.append(b[m])
    A = np.concatenate(A)
    B = np.concatenate(B)
    coppie = np.unique(np.stack([A, B], 1), axis=0)
    A, B = coppie[:, 0], coppie[:, 1]

    def normali_aree(V):
        p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        c = np.cross(p1 - p0, p2 - p0)
        ar = np.linalg.norm(c, axis=1) * 0.5
        return c / np.maximum(ar[:, None] * 2, 1e-12), ar, (p0 + p1 + p2) / 3

    N, ar, C = normali_aree(V)
    sigma_c = np.mean(np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)) * 2
    for _ in range(iter_normali):
        dc = np.linalg.norm(C[A] - C[B], axis=1)
        dn = np.linalg.norm(N[A] - N[B], axis=1)
        w = ar[B] * np.exp(-(dc / sigma_c) ** 2) * np.exp(-(dn / sigma_n) ** 2)
        Nn = N.copy()
        np.add.at(Nn, A, N[B] * w[:, None])
        N = Nn / np.maximum(np.linalg.norm(Nn, axis=1)[:, None], 1e-12)
    for _ in range(iter_vertici):
        C = (V[F[:, 0]] + V[F[:, 1]] + V[F[:, 2]]) / 3
        d = np.zeros_like(V)
        cnt = np.zeros(nv)
        for k in range(3):
            vk = F[:, k]
            np.add.at(d, vk, N * np.sum(N * (C - V[vk]), axis=1)[:, None])
            np.add.at(cnt, vk, 1)
        V = V + d / np.maximum(cnt[:, None], 1)
    for v, c in zip(bm.verts, V):
        v.co = c


def liscia_locale(bm, facce, giri=8):
    vs = {v for f in facce for v in f.verts}
    vs |= {e.other_vert(v) for v in list(vs) for e in v.link_edges}
    for _ in range(giri):
        nuovi = {v: sum((e.other_vert(v).co for e in v.link_edges), v.co * 0) / len(v.link_edges) for v in vs}
        for v, c in nuovi.items():
            v.co = v.co.lerp(c, 0.5)


def pulisci(o, angolo_spigolo=30, dissolvi_gradi=3.0):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    prima, _ = misura(bm)
    ripara(bm)
    denoise(bm, sigma_n=2 * math.sin(math.radians(angolo_spigolo) / 2))
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(dissolvi_gradi), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    _m, inters = misura(bm)
    bm.faces.ensure_lookup_table()
    pieghe = [f for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(150) for f in e.link_faces]
    liscia_locale(bm, [bm.faces[i] for i in inters] + pieghe)
    ripara(bm)
    dopo, _ = misura(bm)
    bm.to_mesh(o.data)
    bm.free()
    for f in o.data.polygons:
        f.use_smooth = False
    return {"prima": prima, "dopo": dopo}


if "OGGETTO" in globals():
    result = pulisci(bpy.data.objects[OGGETTO], globals().get("ANGOLO_SPIGOLO", 30))  # noqa: F821
