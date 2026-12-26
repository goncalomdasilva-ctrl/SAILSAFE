#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Confere a eletrónica desenhada em build_eletronica_v1.py antes de a mostrar a alguém.

1. As duas pontas de cada fio tocam num componente (nada acaba no ar).
2. Nenhum fio nem componente atravessa outro, nem a madeira, nem a espuma.
3. Nenhum fio dobra mais apertado do que aguenta.
4. O que é da caixa cabe dentro da caixa.

Uso:  python3 tools/confere_eletronica.py     (sai com 1 se houver erros)
Requer: cadquery, numpy
"""
import os
import runpy
import subprocess
import sys

import cadquery as cq
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
PARTES = min(4, os.cpu_count() or 1)
if len(sys.argv) < 2:
    # reparte o trabalho por vários processos, porque a verificação toda seguida demora quase um minuto
    filhos = [subprocess.Popen([sys.executable, os.path.abspath(__file__), str(k)], stdout=subprocess.PIPE, text=True, encoding="utf-8") for k in range(PARTES)]
    linhas = [x for f in filhos for x in f.communicate()[0].splitlines()]
    assert all(f.returncode == 0 for f in filhos), "uma das partes da verificação não chegou ao fim"
    vistos = sorted({x for x in linhas if x.startswith("ERRO")}, key=lambda e: ("_BB" in e, e))      # bombordo é o espelho: vem depois
    print("\n".join(vistos + [next(x for x in linhas if x.startswith("total"))[6:] + ", %d erros" % len(vistos)]))
    sys.exit(1 if vistos else 0)
RESTO = int(sys.argv[1])
sys.argv = ["x"]
import caixa_ip66 as ip  # noqa: E402
mad = runpy.run_path(os.path.join(AQUI, "build_madeira_v8.py"), run_name="lib")["asm"]
ele = runpy.run_path(os.path.join(AQUI, "build_eletronica_v1.py"), run_name="lib")
from pecas_eletronica import CABOS, COMPS, amostra, forma_cq  # noqa: E402

FOLGA = .25          # mm de encosto que não contam como choque
MIN_CURVA = 1.7      # raio mínimo ao eixo, em diâmetros do fio (silicone e PVC finos)
erros, avisos = [], []


def dist(f, q):
    """distância de cada ponto à superfície da forma (negativa por dentro); caixas e cilindros"""
    if f["tipo"] == "caixa":
        ex, ez = np.array(f["ex"]), np.array(f["ez"])
        r = q - np.array(f["c"])
        a = np.abs(np.stack([r @ ex, r @ np.cross(ez, ex), r @ ez], 1)) - np.array(f["dim"]) / 2
        return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0)
    e, r = np.array(f["e"]), q - np.array(f["p"])
    h = r @ e
    raio = np.linalg.norm(r - np.outer(h, e), axis=1) - max(f["d"], f["d2"]) / 2
    a = np.stack([raio, np.abs(h - f["h"] / 2) - f["h"] / 2], 1)
    return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0)


def bb(s):
    b = s.BoundingBox()
    return np.array([[b.xmin, b.ymin, b.zmin], [b.xmax, b.ymax, b.zmax]])


def separados(a, b, m=0.0):
    return bool((a[1] + m < b[0]).any() or (b[1] + m < a[0]).any())


solidos = {n: [(f, forma_cq(f)) for f in c.formas if not f["fino"]] for n, c in COMPS.items()}
caixas = {n: [bb(s) for _, s in v] for n, v in solidos.items()}
linhas = {n: np.array(amostra(c.segs, passo=1.0)) for n, c in CABOS.items()}
tubos = {n: c.cq() for n, c in CABOS.items()}

# ------------------------------------------------ 1. pontas ligadas
donos = {}
for n, c in CABOS.items():
    for ponta, k in (("início", 0), ("fim", -1)):
        q = linhas[n][k:k + 1] if k == 0 else linhas[n][-1:]
        perto = {}
        for m, formas in solidos.items():
            for (f, s), b in zip(formas, caixas[m]):
                if (q[0] < b[0] - 2).any() or (q[0] > b[1] + 2).any():
                    continue
                if f["tipo"] == "malha":
                    d = s.distance(cq.Vertex.makeVertex(*q[0]))
                else:
                    d = dist(f, q)[0]
                perto[m] = min(perto.get(m, 9), d)
        bons = {m for m, d in perto.items() if d <= .5}
        # um fio também pode acabar noutro fio (emenda) ou na ponta do cabo de onde sai
        for m, l in linhas.items():
            if m != n and np.linalg.norm(l - q[0], axis=1).min() <= (CABOS[m].d + CABOS[n].d) / 2 + .1:
                bons.add(m)
        # o motor, a camisa e o jato estão no modelo da madeira
        for r in mad.children:
            if r.name.startswith("referencia") and "IP66" not in r.name:
                if any(x.isInside(cq.Vector(*q[0]), .3) or x.distance(cq.Vertex.makeVertex(*q[0])) < .5
                       for v in r.obj.vals() for x in v.Solids()):
                    bons.add(r.name)
        donos.setdefault(n, []).append(bons)
        if not bons and not (n.startswith("agua_3") and ponta == "fim"):      # a água sai para fora do barco
            erros.append("ponta solta: %s (%s) em %s" % (n, ponta, np.round(q[0], 1)))

# ------------------------------------------------ 2. choques
# fios que passam mesmo por dentro da peça (manga da emenda, bucim, abraçadeira)
ATRAVESSA = [("potencia_4", "resistencia_10k"), ("cabo_6_fios", "bucim"), ("cabo_6_fios", "abracadeiras"), ("potencia_menos", "emenda")]
nomes = list(CABOS)
fim = {n: 12 for n in CABOS}
def fios_e_pecas(resto, partes):
    for i, n in enumerate(nomes):
        if i % partes != resto:
            continue
        l, r = linhas[n], CABOS[n].d / 2
        s = np.arange(len(l)) / max(1, len(l) - 1) * CABOS[n].comprimento
        livre = np.minimum(s, s[-1] - s)
        cx = np.array([l.min(0) - r, l.max(0) + r])
        for m in nomes[i + 1:]:
            k = linhas[m]
            lim = r + CABOS[m].d / 2 - FOLGA
            if separados(cx, np.array([k.min(0), k.max(0)]), lim):
                continue
            d = np.linalg.norm(l[:, None] - k[None], axis=2)
            a, b = np.unravel_index(d.argmin(), d.shape)
            if d[a, b] < lim:
                dn, dm = donos[n][0] | donos[n][1], donos[m][0] | donos[m][1]
                sm = min(b, len(k) - 1 - b) / max(1, len(k) - 1) * CABOS[m].comprimento
                if m in dn and livre[a] < 9 or n in dm and sm < 9 or dn & dm and livre[a] < 9 and sm < 9:
                    continue                                  # acabam no mesmo sítio ou um é emenda do outro
                erros.append("fios cruzados: %s e %s, %.1f mm entre eixos (mínimo %.1f) em %s" % (n, m, d[a, b], lim, np.round(l[a], 0)))
        for m, formas in solidos.items():
            meu = m in donos[n][0] or m in donos[n][1]
            if any(n.startswith(x) and m.startswith(y) for x, y in ATRAVESSA):
                continue
            for (f, sol), b in zip(formas, caixas[m]):
                if separados(cx, b):
                    continue
                if f["tipo"] == "malha":
                    v = tubos[n].intersect(sol).Volume() if tubos[n].isValid() else 0
                    if v > (4 if meu else .6):
                        erros.append("fio dentro de peça: %s em %s/%s, %.1f mm³" % (n, m, f["sub"], v))
                    continue
                d = dist(f, l) - r
                if meu:
                    d = np.where(livre < fim[n], 9, d)
                if d.min() < -FOLGA:
                    erros.append("fio dentro de peça: %s em %s/%s, %.1f mm em %s" % (n, m, f["sub"], -d.min(), np.round(l[d.argmin()], 0)))


# pares que estão mesmo encostados ou enfiados um no outro
ENCAIXES = [("caixa_IP66", "janela"), ("caixa_IP66", "bucim"), ("caixa_IP66", "interruptor"), ("caixa_IP66", "antena_"), ("caixa_IP66", "caixa_IP66"),
            ("janela", "camara"), ("camara", "fita"), ("raspberry", "fita"), ("raspberry", "usb_pi"), ("raspberry", "fichas_GPIO"), ("raspberry", "alimentacao"),
            ("raspberry", "espacadores"), ("ponte", "espacadores"), ("esp32", "usb_esp32"), ("radio", "usb_radio"), ("radio", "rabicho"), ("chave_tomada", "chave_base"),
            ("rele", "diodo"), ("ESC", "ficha"), ("resistencia_10k", "rele"), ("ligador", "placa"), ("antena", "antena"), ("chave_tomada", "chave_de"),
            ("modulo", "painel"), ("wago", "condensador")]


def encaixa(a, b):
    return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in ENCAIXES)


cn = list(solidos)


def pecas_e_pecas(resto, partes):
    for i, a in enumerate(cn):
        if i % partes != resto:
            continue
        for b in cn[i + 1:]:
            if encaixa(a, b):
                continue
            for (fa, sa), ba in zip(solidos[a], caixas[a]):
                for (fb, sb), bb2 in zip(solidos[b], caixas[b]):
                    if separados(ba, bb2, -.05):
                        continue
                    v = sa.intersect(sb).Volume()
                    if v > .5:
                        erros.append("peças sobrepostas: %s/%s e %s/%s, %.1f mm³" % (a, fa["sub"], b, fb["sub"], v))


# ------------------------------------------------ contra a madeira e a espuma
def contra_a_madeira(resto, partes):
    for i, filho in enumerate(mad.children):
        if i % partes != resto:
            continue
        if "IP66" in filho.name and "referencia" in filho.name:
            continue
        ps = filho.obj.vals()
        pb = [bb(p) for p in ps]
        ref = filho.name.startswith("referencia")
        for n in CABOS:
            if ref and n.startswith(("agua", "fase")):
                continue
            l = linhas[n]
            r = CABOS[n].d / 2
            for p, b in zip(ps, pb):
                if separados(np.array([l.min(0) - r, l.max(0) + r]), b):
                    continue
                v = tubos[n].intersect(p).Volume()
                if v > .6:
                    erros.append("fio na madeira ou espuma: %s em %s, %.1f mm³" % (n, filho.name, v))
        for m, formas in solidos.items():
            for (f, s), sb in zip(formas, caixas[m]):
                for p, b in zip(ps, pb):
                    if separados(sb, b, -.05):
                        continue
                    v = s.intersect(p).Volume()
                    if v > .6:
                        erros.append("peça na madeira ou espuma: %s/%s em %s, %.1f mm³" % (m, f["sub"], filho.name, v))


# ------------------------------------------------ 3. curvas
for n, c in CABOS.items():
    if c.raio < MIN_CURVA * c.d and not n.startswith(("arco", "condensador")):
        erros.append("curva apertada: %s, raio %.1f para um fio de %.1f" % (n, c.raio, c.d))

# ------------------------------------------------ 4. dentro da caixa, com a tampa fechada
LIVRE = ip.cavidade().val()
FORA = ("caixa", "janela", "antena_LoRa", "antena_passagem", "bucim", "interruptor", "camara", "cintas")


def dentro_da_caixa(resto, partes):
    for i, (m, formas) in enumerate(solidos.items()):
        if i % partes != resto:
            continue
        if m.endswith(("_EB", "_BB")) and not m.startswith("bornes") or m.startswith(FORA):
            continue
        v = sum(s.Volume() - s.intersect(LIVRE).Volume() for _, s in formas)
        if v > 1:
            erros.append("não cabe na caixa: %s, %.0f mm³ de fora" % (m, v))
    for i, (n, t) in enumerate(tubos.items()):
        if i % partes == resto and not n.endswith(("_EB", "_BB")) and t.Volume() - t.intersect(LIVRE).Volume() > 1:
            erros.append("fio fora da caixa: %s" % n)


fios_e_pecas(RESTO, PARTES)
pecas_e_pecas(RESTO, PARTES)
contra_a_madeira(RESTO, PARTES)
dentro_da_caixa(RESTO, PARTES)
for e in erros:
    print("ERRO ", e)
print("total %d fios, %d componentes" % (len(CABOS), len(COMPS)))
