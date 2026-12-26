#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Barco em 3D numa só página, para abrir no telemóvel ou no browser, mesmo sem internet.

Lê os modelos de build_madeira_v8.py e build_eletronica_v1.py e as medidas de lista_corte_4mm.py. A página é leve de
propósito: malha simplificada, coordenadas a 0,1 mm, nenhuma biblioteca, e só desenha
quando alguma coisa muda.

Uso:  python3 tools/ver_3d.py [ficheiro.html]     (por omissão madeira_corte_4mm/05_Barco_em_3D.html)
Requer: cadquery
"""
import base64
import json
import math
import os
import re
import runpy
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(AQUI), "madeira_corte_4mm", "05_Barco_em_3D.html")
sys.path.insert(0, AQUI)
import lista_corte_4mm as lista  # noqa: E402

ARESTA = math.cos(math.radians(50))        # dobra a partir da qual se desenha uma linha


def menos(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vet(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def esc(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def uni(a):
    m = math.sqrt(esc(a, a)) or 1
    return (a[0] / m, a[1] / m, a[2] / m)


def malha(pontos, tris):
    """junta vértices repetidos (a 0,1 mm) e tira as arestas vivas: (vértices, triângulos, linhas)."""
    idx, vs, novo = {}, [], []
    for p in pontos:
        k = tuple(round(c * 10) for c in p)
        if k not in idx:
            idx[k] = len(vs)
            vs.append(k)
        novo.append(idx[k])
    ts = [tuple(novo[i] for i in t) for t in tris]
    ts = [t for t in ts if len(set(t)) == 3]
    lados = {}
    for a, b, c in ts:
        nrm = uni(vet(menos(vs[b], vs[a]), menos(vs[c], vs[a])))
        for u, v in ((a, b), (b, c), (c, a)):
            lados.setdefault((min(u, v), max(u, v)), []).append(nrm)
    linhas = [k for k, ns in lados.items() if len(ns) != 2 or esc(*ns) < ARESTA]
    return vs, ts, linhas


def afasta(grupo, nome, y, ref):
    """para onde vai cada peça na vista 'Peças separadas' (popa, lado, cima)."""
    lado = 1 if y > 0 else -1
    fora = 1 if abs(y) > 117 else -1
    if grupo.startswith(("casco", "tampa")) or nome.endswith(("_EB", "_BB")):
        d = [0, lado * 170, 0]
        if ref == "P1":
            d[1] += lado * fora * 110
        d[2] = {"P2": -120, "P3": 190, "P10": 250, "P9": 320, "P11": 360, "P6": 60, "P7": 60, "P8": 60}.get(ref, 0)
        if nome.startswith("junta"):
            d[2] = 285
        if ref in ("L1", "L2"):
            d[2] = 140
        d[0] = {"P4": 130, "P5": 70, "P12": -130, "J1": 300, "J2": 300, "J3": 350, "J4": 250}.get(ref, 0)
        if ref == "J2":
            d[2] = 60
        if ref == "J1":
            d[1] += lado * fora * 45
        if nome.startswith(("jato", "acoplador")):
            d[0] = 190
        if nome.startswith(("motor", "camisa")):
            d[0] = 20
        return d
    if re.match(r"T\d", grupo):
        d = [0, 0, 430]
        if ref in ("TR1", "TR4"):
            d[0] = -45 if "vante" in nome else 45
        if ref in ("TR2", "TR5"):
            d[2] += 45 if "cima" in nome else -45
        if ref in ("TR3", "TR6"):
            d[1] = lado * 50
        return d
    return [0, 0, 640 if nome == "caixa_IP66" else 560]


def cor(nome, ref, tipo):
    if tipo == "espuma":
        return "9cc7e8"
    if tipo == "junta":
        return "2a2a2a"
    for k, c in (("motor", "1b8fc0"), ("camisa", "4fae62"), ("acoplador", "c9ced3"), ("jato", "2f333a"), ("caixa", "8f979e")):
        if nome.startswith(k):
            return c
    if ref[:1] == "J":
        return "c9764a"
    if ref in ("L1", "L2", "C1"):
        return "a87443"
    return "cfa468" if ref[:2] == "TR" else "c89a5c" if ref == "P5" else "dcb985"


pecas, dados = [], []


def junta(grupo, nome, ref, tipo, c, vs, ts, ls, d):
    dados.append(struct.pack("<%dh" % (3 * len(vs)), *[x for v in vs for x in v])
                 + struct.pack("<%dH" % (3 * len(ts)), *[x for t in ts for x in t])
                 + struct.pack("<%dH" % (2 * len(ls)), *[x for t in ls for x in t]))
    pecas.append([grupo, nome, ref, tipo, c, d, len(vs), len(ts), len(ls)])


def modelo():
    sys.argv = ["build_madeira_v8.py"]
    asm = runpy.run_path(os.path.join(AQUI, "build_madeira_v8.py"), run_name="lib")["asm"]
    for filho in asm.children:
        grupo, nome = filho.name.split("/")
        pts, tris = [], []
        for s in filho.obj.vals():
            v, t = s.tessellate(0.5, 0.55)
            tris += [tuple(i + len(pts) for i in x) for x in t]
            pts += [(p.x, p.y, p.z) for p in v]
        vs, ts, ls = malha(pts, tris)
        ref = (re.match(r"(P\d+|TR\d|L\d|C1|J\d)", nome) or [""])[0]
        tipo = "espuma" if "XPS" in nome else "junta" if "junta" in nome else "ref" if grupo == "referencia" else "madeira"
        ys = [v[1] / 10 for v in vs]
        junta(grupo, nome, ref, tipo, cor(nome, ref, tipo), vs, ts, ls,
              afasta(grupo, nome, (min(ys) + max(ys)) / 2, ref))


def eletronica():
    """caixa por dentro, bucins, cabos e o que vai em cada casco, de build_eletronica_v1.py."""
    sys.argv = ["build_eletronica_v1.py"]
    lib = runpy.run_path(os.path.join(AQUI, "build_eletronica_v1.py"), run_name="lib")
    for nome, (forma, c) in lib["pecas"].items():
        if nome.startswith("caixa_IP66"):
            continue                                     # já vem do modelo de madeira
        pts, tris = [], []
        for s in forma.solids().vals():
            v, t = s.tessellate(0.4, 0.7)
            tris += [tuple(i + len(pts) for i in x) for x in t]
            pts += [(p.x, p.y, p.z) for p in v]
        rgb = "".join("%02x" % round(255 * x) for x in lib["COR"][c].toTuple()[:3])
        tipo = "cabo" if nome.startswith(("cabo", "bucim", "ficha", "fio", "resistencia")) else "elet"
        ys = [p[1] for p in pts]
        lado = 1 if sum(ys) > 0 else -1
        no_casco = nome.endswith(("_EB", "_BB"))
        junta("eletronica", nome, "", tipo, rgb, *malha(pts, tris), [0, lado * 170, 90] if no_casco else [0, 0, 640])


if __name__ == "__main__":
    modelo()
    eletronica()
    nomes = {p["ref"]: "%s · %s · %s mm · %d no total" % (p["ref"], p["nome"], lista.medidas(p), p["qtd"]) for p in lista.PECAS}
    nomes["P12"] = "Proa (P12, P13 e P14)"
    html = open(os.path.join(AQUI, "ver_3d.html"), encoding="utf-8").read()
    html = html.replace('"@PECAS@"', json.dumps(pecas, ensure_ascii=False, separators=(",", ":")))
    html = html.replace('"@NOMES@"', json.dumps(nomes, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("@DADOS@", base64.b64encode(b"".join(dados)).decode())
    open(SAIDA, "w", encoding="utf-8").write(html)
    print("escrito %s: %d KB, %d peças, %d triângulos" % (SAIDA, len(html.encode()) // 1024, len(pecas), sum(p[7] for p in pecas)))
