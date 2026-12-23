#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plano de corte: as peças da lista arrumadas em cima das duas placas de 4 mm.

Só usa cortes a direito de lado a lado (serra de mesa ou esquadrejadora) e deixa
4 mm entre peças para a lâmina e 5 mm livres a toda a volta da placa. Não roda peças, para o veio ficar como na lista.

Uso:  python3 tools/plano_corte_4mm.py [pasta]     (por omissão madeira_corte_4mm)
Requer: reportlab, rectpack
"""
import math
import os
import random
import sys

import rectpack as rp
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

from lista_corte_4mm import A4, CINZA, DATA, LINHA, MAD, MARGEM, PECAS, REVISAO, VERM, contorno, n

LAMINA = 4
BORDA = 5
PLACAS = [(1000, 1000), (1000, 750)]
CORES = {"P": MAD, "T": HexColor("#cfe0c3"), "L": HexColor("#d9cdea"), "C": HexColor("#f4c9c0"), "J": HexColor("#c5dcec")}


def folga(p):
    return 3 if MARGEM in p["notas"] else 0


class Guilhotina(rp.GuillotineBssfSas):
    """sem juntar sobras: juntá-las dá arranjos que uma serra de mesa não consegue cortar."""
    def __init__(self, w, h, rot=True, *a, **k):
        super().__init__(w, h, rot, merge=False)


def arruma(tentativas=250):
    """experimenta várias ordens (sempre as mesmas) e fica com a que deixa a maior sobra."""
    por_ref = {p["ref"]: p for p in PECAS}
    todas = [(p["ref"], math.ceil(p["w"] + 2 * folga(p)) + LAMINA, math.ceil(p["h"] + 2 * folga(p)) + LAMINA)
             for p in PECAS for _ in range(p["qtd"])]
    sorte, melhor = random.Random(4), None
    for _ in range(tentativas):
        peso = {p["ref"]: sorte.uniform(0.85, 1.15) for p in PECAS}
        k = rp.newPacker(mode=rp.PackingMode.Offline, bin_algo=rp.PackingBin.BFF, rotation=False,
                         pack_algo=Guilhotina, sort_algo=rp.SORT_NONE)
        for ref, w, h in sorted(todas, key=lambda r: -r[1] * r[2] * peso[r[0]]):
            k.add_rect(w, h, ref)
        for w, h in PLACAS:
            k.add_bin(w - 2 * BORDA + LAMINA, h - 2 * BORDA + LAMINA)
        k.pack()
        placas = [[] for _ in PLACAS]
        for b, x, y, w, h, ref in k.rect_list():
            placas[b].append((x + BORDA, y + BORDA, w - LAMINA, h - LAMINA, por_ref[ref]))
        if sum(map(len, placas)) < len(todas):
            continue
        if not all(so_cortes_direitos([(x, y, x + w, y + h) for x, y, w, h, _ in pl]) for pl in placas):
            continue
        sobra = max((PLACAS[1][0] - max(x + w for x, y, w, h, _ in placas[1])) * PLACAS[1][1],
                    (PLACAS[1][1] - max(y + h for x, y, w, h, _ in placas[1])) * PLACAS[1][0])
        if melhor is None or sobra > melhor[0]:
            melhor = (sobra, placas)
    assert melhor, "não há arranjo com todas as peças e só cortes de lado a lado"
    return melhor[1]


def so_cortes_direitos(rs):
    """verdadeiro se o conjunto se separa todo com cortes de lado a lado."""
    if len(rs) <= 1:
        return True
    for a, b in ((0, 2), (1, 3)):
        fim = None
        ordem = sorted(rs, key=lambda r: r[a])
        for i, r in enumerate(ordem):
            if fim is not None and r[a] >= fim + LAMINA - 1e-6:
                return so_cortes_direitos(ordem[:i]) and so_cortes_direitos(ordem[i:])
            fim = r[b] if fim is None else max(fim, r[b])
    return False


def pagina(c, i, itens):
    W, H = A4
    pw, ph = PLACAS[i]
    esc = min((W - 60) / pw, (H - 150) / ph)
    x0, y0 = (W - pw * esc) / 2, H - 100 - ph * esc
    c.setFillColor(HexColor("#111111"))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x0, H - 45, "Placa %d: %d × %d cm" % (i + 1, pw / 10, ph / 10))
    c.setFont("Helvetica", 9)
    c.drawString(x0, H - 62, "%d peças em contraplacado de 4 mm. Só cortes a direito, com %d mm para a lâmina e %d mm livres à volta." % (len(itens), LAMINA, BORDA))
    c.drawString(x0, H - 75, "Medidas em mm. As aberturas (a vermelho) estão cotadas na lista de corte.")
    c.setStrokeColor(HexColor("#111111"))
    c.setFillColor(HexColor("#f3f3f3"))
    c.setLineWidth(1.2)
    c.rect(x0, y0, pw * esc, ph * esc, fill=1, stroke=1)
    vistos = {}
    for x, y, w, h, p in sorted(itens, key=lambda t: (-t[1], t[0])):
        X, Y = x0 + x * esc, y0 + y * esc
        f = folga(p)
        c.setLineWidth(0.6)
        c.setStrokeColor(LINHA)
        c.setFillColor(CORES[p["ref"][0]])
        c.rect(X, Y, w * esc, h * esc, fill=1, stroke=1)
        if p["forma"]:
            pts = contorno(p)
            c.setDash(2, 2)
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                c.line(X + (ax + f) * esc, Y + (ay + f) * esc, X + (bx + f) * esc, Y + (by + f) * esc)
            c.setDash()
        vistos[p["ref"]] = vistos.get(p["ref"], 0) + 1
        com = p["abre"] and (not p["sub"] or feitas.setdefault(p["ref"], 0) < p["sub"][0])
        if com:
            feitas[p["ref"]] = feitas.get(p["ref"], 0) + 1
            c.setStrokeColor(VERM)
            c.setFillColor(HexColor("#ffffff"))
            c.setLineWidth(0.5)
            for a in p["abre"]:
                ax, ay = X + a[1] * esc, Y + a[2] * esc
                if a[0] == "furo":
                    c.circle(ax, ay, a[3] / 2 * esc, fill=1, stroke=1)
                elif a[0] == "arco":
                    ra, topo = a[3] / 2 * esc, Y + a[4] * esc
                    g = c.beginPath()
                    g.moveTo(ax - ra, Y)
                    g.lineTo(ax - ra, topo - ra)
                    g.arcTo(ax - ra, topo - 2 * ra, ax + ra, topo, 180, -180)
                    g.lineTo(ax + ra, Y)
                    c.drawPath(g, fill=1, stroke=1)
                else:
                    aw, ah = a[3] * esc, a[4] * esc
                    c.roundRect(ax - aw / 2, ay - ah / 2, aw, ah, min(aw, ah) / 2 if a[0] == "rasgo" else 0, fill=1, stroke=1)
        c.setFillColor(HexColor("#111111"))
        dim = "%s × %s" % (n(p["w"]), n(p["h"]))
        th = h * esc
        tam = max(4.5, min(10, th * 0.42, w * esc / 4))
        cx, cy = X + w * esc / 2, Y + th / 2
        uma = "%s  %s" % (p["ref"], dim)
        if th < 26 and c.stringWidth(uma, "Helvetica-Bold", tam) < w * esc - 3 and not com:
            c.setFont("Helvetica-Bold", tam)
            c.drawCentredString(cx, cy - tam * 0.35, uma)
        elif com and th < 26 and p["ref"] != "J4":
            c.setFont("Helvetica-Bold", tam)
            c.drawString(X + 3, cy - tam * 0.35, p["ref"])
        else:
            d2 = min(tam * 0.8, (w * esc - 2) / max(c.stringWidth(dim, "Helvetica", 1), .1))
            if com:                       # texto no canto livre de cima
                livre = th - max(a[2] + (a[3] if a[0] == "furo" else a[4]) / 2 for a in p["abre"]) * esc
                if p["ref"] == "J4":      # os furos dos cantos ocupam os lados
                    livre = th - p["abre"][0][4] * esc
                tam = min(tam, max(5, livre * 0.8))
                c.setFont("Helvetica-Bold", tam)
                c.drawString(X + (8 if p["ref"] == "J4" else 3), Y + th - min(livre, tam * 1.3) / 2 - tam * 0.35, p["ref"])
            else:
                c.setFont("Helvetica-Bold", tam)
                c.drawCentredString(cx, cy + 0.5, p["ref"])
                c.setFont("Helvetica", d2)
                c.drawCentredString(cx, cy - d2 - 0.5, dim)
    c.setFont("Helvetica", 9)
    c.setFillColor(HexColor("#111111"))
    y = y0 - 16
    if any(p["forma"] for *_, p in itens):
        c.drawString(x0, y, "Tracejado: medida final da proa. Cortar por fora, com 3 mm a mais.")
        y -= 13
    c.setFont("Helvetica", 8)
    c.setFillColor(CINZA)
    c.drawString(x0, 28, "SAILSAFE · plano de corte %s · %s · as medidas que contam são as da lista de corte" % (REVISAO, DATA))
    c.drawRightString(x0 + pw * esc, 28, "%d / %d" % (i + 1, len(PLACAS)))
    c.showPage()


feitas = {}

if __name__ == "__main__":
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "madeira_corte_4mm")
    arr = arruma()
    c = canvas.Canvas(os.path.join(pasta, "05_Plano_de_corte_4mm_%s.pdf" % REVISAO), pagesize=A4, invariant=1)
    c.setTitle("SAILSAFE — Plano de corte 4 mm %s" % REVISAO)
    for i, itens in enumerate(arr):
        pagina(c, i, itens)
    c.save()
    print("escrito em", pasta, "|", " + ".join(str(len(i)) for i in arr), "peças")
