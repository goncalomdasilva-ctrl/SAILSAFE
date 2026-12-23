#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Barco em 3D numa só página, para abrir no telemóvel ou no browser, mesmo sem internet.

Lê o modelo de build_madeira_v8.py e as medidas de lista_corte_4mm.py. A página é leve de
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


def tubo(pts, raio, lados=8, passo=6):
    """tubo ao longo de uma curva suave que passa pelos pontos."""
    q = [pts[0]] + list(pts) + [pts[-1]]
    eixo = []
    for i in range(1, len(q) - 2):
        for s in range(passo):
            t = s / passo
            eixo.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                              for a, b, c, d in zip(*q[i - 1:i + 3])))
    eixo.append(tuple(pts[-1]))
    vs, ts, lado = [], [], (0, 0, 1)
    for i, p in enumerate(eixo):
        tg = uni(menos(eixo[min(i + 1, len(eixo) - 1)], eixo[max(i - 1, 0)]))
        lado = uni(menos(lado, tuple(c * esc(lado, tg) for c in tg)))
        outro = vet(tg, lado)
        for k in range(lados):
            a = 2 * math.pi * k / lados
            vs.append(tuple(p[j] + raio * (math.cos(a) * lado[j] + math.sin(a) * outro[j]) for j in range(3)))
    for i in range(len(eixo) - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            ts += [(a, b, b + lados), (a, b + lados, a + lados)]
    return vs, ts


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


def cabos():
    """caminho dos cabos: caixa -> abertura da TR4 -> travessa oca -> rasgo da TR5 e da P3 -> casco."""
    for l in (1, -1):
        for k, c in enumerate(("d62828", "1d4ed8")):
            y0, yy = l * (14 + k * 20), l * (80 + k * 10)
            vs, ts = tubo([(405, y0, 178), (440, y0, 166), (470, y0, 166), (483, y0 + l * 14, 164 + k * 5),
                           (485, yy - l * 22, 163 + k * 6), (485, yy, 152), (486, yy, 120), (520, l * (92 + k * 6), 95),
                           (600, l * (108 + k * 8), 70), (690, l * (112 + k * 8), 50)], 2.6)
            junta("cabos", "cabo", "", "cabo", c, *malha(vs, ts), [0, 0, 0])
            hexa = [(x, y0 + 9.5 * math.cos(math.pi * i / 3), 166 + 9.5 * math.sin(math.pi * i / 3)) for x in (440, 462) for i in range(6)]
            tr = [(i, (i + 1) % 6, (i + 1) % 6 + 6) for i in range(6)] + [(i, (i + 1) % 6 + 6, i + 6) for i in range(6)]
            tr += [(0, i + 1, i) for i in range(1, 5)] + [(6, i + 6, i + 7) for i in range(1, 5)]
            junta("cabos", "bucim", "", "cabo", "3a3f46", *malha(hexa, tr), [0, 0, 0])


if __name__ == "__main__":
    modelo()
    cabos()
    nomes = {p["ref"]: "%s · %s · %s mm · %d no total" % (p["ref"], p["nome"], lista.medidas(p), p["qtd"]) for p in lista.PECAS}
    nomes["P12"] = "Proa (P12, P13 e P14)"
    html = open(os.path.join(AQUI, "ver_3d.html"), encoding="utf-8").read()
    html = html.replace('"@PECAS@"', json.dumps(pecas, ensure_ascii=False, separators=(",", ":")))
    html = html.replace('"@NOMES@"', json.dumps(nomes, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("@DADOS@", base64.b64encode(b"".join(dados)).decode())
    open(SAIDA, "w", encoding="utf-8").write(html)
    print("escrito %s: %d KB, %d peças, %d triângulos" % (SAIDA, len(html.encode()) // 1024, len(pecas), sum(p[7] for p in pecas)))
