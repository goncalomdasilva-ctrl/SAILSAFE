#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Documento de corte para o carpinteiro: escreve o PDF e o CSV.

O PDF traz a lista, o plano da placa e um desenho cotado por peça. Vem tudo da mesma
tabela, para não poder discordar. O modelo 3D
(build_madeira_v8.py) também lê daqui as aberturas.

Uso:  python3 tools/lista_corte_4mm.py [pasta]     (por omissão madeira_corte_4mm)
Requer: reportlab

POPA: o motor entra por dentro e o jato fica por fora. Só a ponta do motor (5 mm)
atravessa a P4; a camisa de água, mais larga, fica no recorte da P5.
"""
import csv
import math
import os
import sys

try:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas
except ImportError:            # o modelo 3D só precisa da tabela, não do PDF
    canvas, A4 = None, (0, 0)

    def HexColor(_):
        return None

DATA = "26.12.2026"
REVISAO = "R9"

ESP_FUNDO = 4.0            # contraplacado do fundo
MOTOR = 24.0               # diâmetro da ponta do motor, que tem 5 mm livres
CAMISA = 32.0              # diâmetro da camisa de água (medido)
BICO = 7.0                 # quanto o bico da frente sai da camisa (tirado de uma foto, cerca de)

FURO_MOTOR = MOTOR + 1                     # P4: folga para o verniz
EIXO = ESP_FUNDO + CAMISA / 2 + 2          # altura do veio: a camisa passa 2 mm acima do fundo
ARCO = (CAMISA + 4, EIXO + CAMISA / 2 + BICO + 5 - ESP_FUNDO)     # P5: largura, altura


# Tampa por fora da popa, sobre a zona aberta do veio do jato (medidas por dentro)
T_COMP, T_LARG, T_ALT = 40, 34, 32         # jato medido: 29 de largo e 27 de alto


# Aberturas, medidas do canto inferior esquerdo da peça até ao CENTRO:
#   ("furo", x, y, diâmetro) | ("rasgo", x, y, larg, alt) | ("vao", x, y, larg, alt)
# | ("arco", x, y, larg, alt)
# | ("entalhe", x, y, larg, alt)
# rasgo = pontas redondas; vão = cantos retos; arco = aberto na borda de baixo, topo redondo;
# entalhe = aberto na borda de baixo, cantos retos.
def peca(ref, nome, qtd, w, h, *, abre=(), forma=None, area=None, notas=(),
         sub=None):
    return dict(ref=ref, nome=nome, qtd=qtd, w=w, h=h, abre=list(abre), forma=forma,
                area=area, notas=list(notas), sub=sub)


def tubos(w, y0):
    return [("furo", w / 2 - 20, 70 - y0, 8, "tubo de refrigeração"),
            ("furo", w / 2 + 20, 70 - y0, 8, "tubo de refrigeração")]


COLAR = "Peças soltas de 4 mm: cortar todas, sem colar."      # nós é que as colamos 2 a 2

PECAS = [
    peca("P1", "Pele lateral", 4, 600, 146),
    peca("P2", "Pele do fundo", 2, 600, 108, notas=["Lisa, sem aberturas."]),
    peca("P3", "Pele do convés", 2, 600, 108, 
         abre=[("vao", 141, 60, 155, 55, "escotilha da bateria"),
               ("vao", 492.5, 54, 155, 55, "escotilha do motor"),
               ("rasgo", 285, 22, 24, 30, "cabos para a caixa"),
               ("rasgo", 326, 82, 16, 30, "chave de corte (loop key)")],
         notas=["As duas são iguais. Não fazer uma espelhada.", "No barco: a esquerda do desenho é a frente e a borda de baixo é o lado de dentro."]),
    peca("P4", "Pele da popa", 2, 116, 146,
         abre=[("furo", 58, EIXO, FURO_MOTOR, "ponta do motor")] + tubos(116, 0)),
    peca("P5", "Reforço da popa", 4, 108, 138,
         abre=[("arco", 54, ARCO[1] / 2, *ARCO, "camisa de água do motor")] + tubos(108, ESP_FUNDO),
         notas=[COLAR, "Os furos B e C têm de coincidir com os da P4. Se der, cortar as 4 empilhadas, para ficarem iguais."]),
    peca("P6", "Fundo do alojamento", 2, 173, 70),
    peca("P7", "Parede comprida do alojamento", 4, 173, 62),
    peca("P8", "Parede curta do alojamento", 4, 62, 62, sub=(2, "com abertura", "lisas"),
         abre=[("rasgo", 31, 38, 40, 26, "cabos da bateria")],
         notas=["2 peças com a abertura e 2 lisas."]),
    peca("P9", "Tampa da escotilha", 4, 185, 85,
         notas=["Lisa, sem furos."]),
    peca("P10", "Aro da escotilha", 4, 185, 85, abre=[("vao", 92.5, 42.5, 155, 55, "vazado ao centro")]),
    peca("P11", "Reforço da tampa da escotilha", 4, 153, 53),
    peca("P12", "Proa, face de cima", 2, 202.2, 116, forma=(55.5, 60.5)),
    peca("P13", "Proa, face de baixo", 2, 201.2, 116, forma=(55.5, 60.5)),
    peca("P14", "Proa, face lateral", 4, 207.6, 146, forma=(22, 116),
         notas=["Não é simétrica: em baixo sobem 22 e em cima descem 31."]),
    peca("TR1", "Travessa da frente e de trás, face", 8, 334, 40, notas=[COLAR]),
    peca("TR2", "Travessa da frente e de trás, cima / baixo", 8, 334, 29, notas=[COLAR]),
    peca("TR3", "Travessa da frente e de trás, topo", 8, 45, 40, notas=[COLAR]),
    peca("TR4", "Travessa do meio, face", 2, 342, 40, sub=(1, "com furos", "lisa"),
         abre=[("furo", x, 28, 14, "cabo para a caixa estanque") for x in (154.5, 187.5)],
         notas=["1 peça com os 2 furos e 1 lisa."]),
    peca("TR5", "Travessa do meio, cima / baixo", 2, 342, 37, sub=(1, "com aberturas", "lisa"),
         abre=[("rasgo", 86, 18.5, 30, 24, "cabos do casco"),
               ("rasgo", 256, 18.5, 30, 24, "cabos do casco")],
         notas=["1 peça com as aberturas e 1 lisa."]),
    peca("TR6", "Travessa do meio, topo", 2, 45, 40),
    peca("L1", "Longarina do convés, trás", 4, 170, 28, notas=[COLAR]),
    peca("L2", "Longarina do convés, frente", 4, 45, 28, notas=[COLAR]),
    peca("C1", "Calço da caixa estanque", 16, 45, 20),
    peca("J1", "Tampa do jato, lado", 4, T_COMP, T_ALT),
    peca("J2", "Tampa do jato, cima", 2, T_COMP, T_LARG + 8),
    peca("J3", "Tampa do jato, trás", 2, T_LARG, T_ALT,
         notas=["Lisa, sem recortes."]),
    peca("J4", "Tampa do jato, aro", 2, T_LARG + 32, T_ALT + 16,
         abre=[("entalhe", T_LARG / 2 + 16, T_ALT / 2 + 2, T_LARG + 8, T_ALT + 4, "encaixe da tampa")]
         + [("furo", x, y, 3, "parafuso") for x in (6, T_LARG + 26) for y in (12, 36)]),
]


def n(v):
    """12.0 -> 12 ; 63.5 -> 63,5"""
    return ("%.1f" % v).rstrip("0").rstrip(".").replace(".", ",")


def contorno(p):
    if p["forma"]:
        a, b = p["forma"]
        return [(0, a), (p["w"], 0), (p["w"], p["h"]), (0, b)]
    return [(0, 0), (p["w"], 0), (p["w"], p["h"]), (0, p["h"])]


def area_abertura(a):
    if a[0] == "furo":
        return math.pi * a[3] ** 2 / 4
    w, h = a[3], a[4]
    if a[0] in ("vao", "entalhe"):
        return w * h
    r = min(w, h) / 2
    return w * h - (4 - math.pi) * r * r * (0.5 if a[0] == "arco" else 1)


def area(p, abertas=True):
    pts = contorno(p)
    s = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2
    return s - (sum(area_abertura(a) for a in p["abre"]) if abertas else 0)


def texto_abertura(a):
    if a[0] == "furo":
        return "Ø%s" % n(a[3])
    return "%s × %s%s" % (n(a[3]), n(a[4]), {"rasgo": ", pontas redondas", "arco": ", topo redondo",
                                                "entalhe": ", aberto em baixo"}.get(a[0], ""))


# ------------------------------------------------------------ medidas de corte --
FOLGA_PROA = 3             # a proa corta-se maior e acerta-se à mão


def corte(p):
    """(largura, altura, contorno, desvio) do que o carpinteiro corta.

    Só muda nas peças da proa: cada aresta sai 3 mm para fora e as medidas são
    arredondadas ao mm, sempre para mais. desvio = onde fica a medida final lá dentro.
    """
    if not p["forma"]:
        return p["w"], p["h"], contorno(p), (0, 0)
    (a, b), w, h, m = p["forma"], p["w"], p["h"], FOLGA_PROA
    s1, s2 = -a / w, (h - b) / w
    baixo = lambda x: a + s1 * x - m * math.hypot(1, s1)
    cima = lambda x: b + s2 * x + m * math.hypot(1, s2)
    y0 = baixo(w + m)
    comp, alto = math.ceil(w + 2 * m), math.ceil(cima(w + m) - y0)
    e0, e1 = math.floor(baixo(-m) - y0), math.ceil(cima(-m) - y0)
    dy = (alto - (cima(w + m) - y0)) / 2 - y0
    return comp, alto, [(0, e0), (comp, 0), (comp, alto), (0, e1)], ((comp - w) / 2, dy)


def medidas(p):
    w, h, pts, _ = corte(p)
    if p["forma"]:
        return "Trapézio %s / %s, comprimento %s" % (n(h), n(pts[3][1] - pts[0][1]), n(w))
    return "%s × %s" % (n(w), n(h))


# ------------------------------------------------------------- plano da placa --
# Tiras ao comprido da placa, de cima para baixo: (largura da tira, peças da esquerda para a direita)
PLACA, LAMINA, BORDA = (2500, 1250), 4, 5
TIRAS = [
    (153, [("P14", 4), ("P12", 2), ("P13", 2), ("P4", 2), ("P5", 4)]),
    (146, [("P1", 4)]),
    (108, [("P2", 2), ("P3", 2)]),
    (85, [("P9", 4), ("P10", 4), ("P6", 2)]),
    (62, [("P7", 4), ("P8", 4), ("P11", 4), ("J4", 2), ("J2", 2), ("TR2", 1)]),
    (40, [("TR1", 7), ("TR3", 2)]),
    (40, [("TR1", 1), ("TR4", 2), ("TR3", 6), ("TR6", 2), ("TR5", 2), ("J1", 4), ("J3", 2)]),
    (29, [("TR2", 7)]),
    (28, [("L1", 4), ("L2", 4), ("C1", 16)]),
]


def plano():
    """[(tira, x, y, largura, altura, peça, leva aberturas?)], com y a partir de baixo; e a sobra."""
    por_ref, usadas, saida = {p["ref"]: p for p in PECAS}, {}, []
    y = PLACA[1] - BORDA
    for i, (alto, itens) in enumerate(TIRAS, 1):
        x = BORDA
        for ref, qtd in itens:
            p = por_ref[ref]
            w, h = corte(p)[:2]
            assert h <= alto, "%s não cabe na tira %d" % (ref, i)
            for _ in range(qtd):
                k = usadas[ref] = usadas.get(ref, 0) + 1
                saida.append((i, x, y - h, w, h, p, bool(p["abre"]) and (not p["sub"] or k <= p["sub"][0])))
                x += w + LAMINA
        assert x - LAMINA <= PLACA[0] - BORDA, "tira %d comprida de mais" % i
        y -= alto + LAMINA
    assert usadas == {p["ref"]: p["qtd"] for p in PECAS}, "quantidades diferentes da lista"
    assert y >= BORDA
    return saida, y


# ---------------------------------------------------------------------- PDF --
AZUL, CINZA, VERM, PRETO = HexColor("#1f3a5f"), HexColor("#666666"), HexColor("#b3261e"), HexColor("#111111")
MAD, LINHA, BRANCO = HexColor("#e9d2a6"), HexColor("#6b4f2a"), HexColor("#ffffff")
CORES = {"P": MAD, "T": HexColor("#cfe0c3"), "L": HexColor("#d9cdea"), "C": HexColor("#f4c9c0"), "J": HexColor("#c5dcec")}
W, H = A4


def txt(c, x, y, t, tam=9, cor=PRETO, negrito=False, onde="e"):
    c.setFillColor(cor)
    c.setFont("Helvetica-Bold" if negrito else "Helvetica", tam)
    {"e": c.drawString, "c": c.drawCentredString, "d": c.drawRightString}[onde](x, y, t)


def larg(t, tam, negrito=False):
    return stringWidth(t, "Helvetica-Bold" if negrito else "Helvetica", tam)


def rotulo(c, x, y, t, tam):
    """texto a vermelho com fundo da cor da madeira, para não ficar riscado pelas cotas."""
    c.setFillColor(MAD)
    c.rect(x - 1, y - 1.5, larg(t, tam, True) + 2, tam, fill=1, stroke=0)
    txt(c, x, y, t, tam, VERM, True)


def seta(c, x0, y0, x1, y1):
    c.line(x0, y0, x1, y1)
    ang = math.atan2(y1 - y0, x1 - x0)
    t = min(5, math.hypot(x1 - x0, y1 - y0) / 3)
    for (x, y, s) in ((x0, y0, 1), (x1, y1, -1)):
        for d in (0.4, -0.4):
            c.line(x, y, x + s * t * math.cos(ang + d), y + s * t * math.sin(ang + d))


def poligono(c, pts, fill=1):
    g = c.beginPath()
    for i, q in enumerate(pts):
        (g.moveTo if i == 0 else g.lineTo)(*q)
    g.close()
    c.drawPath(g, fill=fill, stroke=1)


def abertura(c, a, X, Y, esc):
    """desenha uma abertura; X e Y passam de mm da peça para a folha."""
    x, r = X(a[1]), a[3] / 2 * esc
    if a[0] == "furo":
        c.circle(x, Y(a[2]), r, fill=1, stroke=1)
    elif a[0] in ("arco", "entalhe"):
        t, b = Y(a[4]), Y(0) - 0.5
        g = c.beginPath()
        g.moveTo(x - r, b)
        if a[0] == "arco":
            g.lineTo(x - r, t - r)
            g.arcTo(x - r, t - 2 * r, x + r, t, 180, -180)
        else:
            g.lineTo(x - r, t)
            g.lineTo(x + r, t)
        g.lineTo(x + r, b)
        c.drawPath(g, fill=1, stroke=1)
    else:
        w, h = a[3] * esc, a[4] * esc
        c.roundRect(x - w / 2, Y(a[2]) - h / 2, w, h, min(w, h) / 2 if a[0] == "rasgo" else 0, fill=1, stroke=1)


def espalha(vals, minimo):
    """afasta etiquetas que ficariam em cima umas das outras."""
    v = sorted(vals)
    pos = list(v)
    for _ in range(60):
        for i in range(len(pos) - 1):
            f = minimo - (pos[i + 1] - pos[i])
            if f > 0:
                pos[i] -= f / 2
                pos[i + 1] += f / 2
    return dict(zip(v, pos))


def desenho(c, p, topo):
    """Meia página por peça. topo = y do topo da meia página."""
    pw, ph, pts, (dx, dy) = corte(p)
    abre, abertas = p["abre"], [a for a in p["abre"] if a[0] not in ("arco", "entalhe")]
    txt(c, 50, topo - 30, "%s — %s" % (p["ref"], p["nome"]), 14, negrito=True)
    txt(c, 50, topo - 47, "Quantidade: %d      Espessura: 4 mm      Medidas em mm" % p["qtd"], 10, negrito=True)
    linhas = len(p["notas"]) + (len(abre) + 2 if abre else 0) + (4 if p["forma"] else 0)
    alt = min(185, 245 - 13 * linhas)
    esc = min(385.0 / pw, alt / ph, 3.2 if pw < 70 else 2.2)
    x0, y0 = (W - pw * esc) / 2 + 5, topo - 84 - ph * esc
    X, Y = (lambda v: x0 + v * esc), (lambda v: y0 + v * esc)

    c.setLineWidth(1.4 if p["forma"] else 1)
    c.setStrokeColor(LINHA)
    c.setFillColor(MAD)
    poligono(c, [(X(a), Y(b)) for a, b in pts])
    if p["forma"]:
        c.setLineWidth(0.8)
        c.setStrokeColor(CINZA)
        c.setDash(4, 3)
        poligono(c, [(X(a + dx), Y(b + dy)) for a, b in contorno(p)], fill=0)
        c.setDash()
        xm = X(pw * 0.68)
        txt(c, xm, Y(ph / 2) + 3, "tracejado: não cortar aqui", 8.5, CINZA, True, "c")
        txt(c, xm, Y(ph / 2) - 8, "(medida final, depois de lixada por nós)", 7.5, CINZA, onde="c")

    # aberturas
    c.setLineWidth(1)
    for a in abre:
        c.setFillColor(BRANCO)
        c.setStrokeColor(VERM)
        abertura(c, a, X, Y, esc)

    # cotas das aberturas: linha fina do centro até à borda, com o número do lado de fora
    fina = HexColor("#7f9cc4")
    c.setLineWidth(0.45)
    c.setStrokeColor(fina)
    xs = espalha({X(a[1]) for a in abre}, 24)
    for a in abre:
        cx = X(a[1])
        cy = Y(0) if a[0] in ("arco", "entalhe") else Y(a[2])
        c.line(cx, cy, cx, y0 - 8)
        c.line(cx, y0 - 8, xs[cx], y0 - 13)
    lados = {"e": [a for a in abertas if a[1] <= pw / 2], "d": [a for a in abertas if a[1] > pw / 2]}
    if len({a[2] for a in abertas}) == 1:          # tudo à mesma altura: basta cotar à esquerda
        lados = {"e": abertas, "d": []}
    ys = {}
    for lado, itens in lados.items():
        s, b = (-1, X(0)) if lado == "e" else (1, X(pw))
        ys[lado] = espalha({Y(a[2]) for a in itens}, 11)
        for a in itens:
            cy = Y(a[2])
            c.line(X(a[1]), cy, b + s * 8, cy)
            c.line(b + s * 8, cy, b + s * 14, ys[lado][cy])
    for a in abre:
        txt(c, xs[X(a[1])], y0 - 22, n(a[1]), 9, AZUL, onde="c")
    for lado, itens in lados.items():
        for a in itens:
            yy = ys[lado][Y(a[2])] - 3
            txt(c, X(0) - 16 if lado == "e" else X(pw) + 16, yy, n(a[2]), 9, AZUL, onde="d" if lado == "e" else "e")

    # nome e medida em cada abertura
    for i, a in enumerate(abre):
        l = "ABCDEFGH"[i]
        cx, cy, r = X(a[1]), Y(a[2]), a[3] / 2 * esc
        if a[0] in ("arco", "entalhe"):
            c.setStrokeColor(VERM)
            c.setLineWidth(0.6)
            t = Y(a[4])
            seta(c, cx + r * 0.45, Y(0), cx + r * 0.45, t - (r - math.sqrt(r * r - (r * 0.45) ** 2) if a[0] == "arco" else 0))
            txt(c, cx + r * 0.45 - 3, Y(a[4] * 0.42), n(a[4]), 8.5, VERM, True, "d")
            seta(c, cx - r, Y(0) + 7, cx + r, Y(0) + 7)
            txt(c, cx - r * 0.45, Y(0) + 10, n(a[3]), 8.5, VERM, True, "c")
            txt(c, cx - r * 0.35, t - (15 if a[0] == "arco" else 13), l, 9.5, VERM, True, "c")
            if a[0] == "arco":
                rotulo(c, cx + r * 0.75 + 5, t - 2, "raio %s" % n(a[3] / 2), 8)
            continue
        med = "Ø%s" % n(a[3]) if a[0] == "furo" else "%s × %s" % (n(a[3]), n(a[4]))
        t = "%s  %s" % (l, med)
        alto = (a[3] if a[0] == "furo" else a[4]) * esc
        if a[0] == "furo":
            c.setStrokeColor(VERM)
            c.setLineWidth(0.5)
            k = min(3, r * 0.6)
            c.line(cx - k, cy, cx + k, cy)
            c.line(cx, cy - k, cx, cy + k)
        if p["ref"] == "TR4":                          # dois furos juntos: um nome de cada lado
            rotulo(c, cx + r + 5 if i else cx - r - 5 - larg(t, 9, True), cy + 4, t, 9)
        elif p["ref"] == "J4":                         # furos juntos: nome por cima
            rotulo(c, cx - larg(t, 7.5, True) / 2, cy + r + 4, t, 7.5)
        elif 2 * r > larg(t, 9, True) + 6 and alto > 24:
            txt(c, cx, cy + 4, t, 9, VERM, True, "c")
        else:
            rotulo(c, cx + r + 4, cy + 3, t, 9)

    # medidas por fora
    c.setStrokeColor(AZUL)
    c.setLineWidth(0.7)
    yb = y0 - (34 if abre else 16)
    seta(c, X(0), yb, X(pw), yb)
    txt(c, X(pw / 2), yb - 12, n(pw), 11, AZUL, True, "c")
    if p["forma"]:
        seta(c, X(pw) + 16, Y(0), X(pw) + 16, Y(ph))
        txt(c, X(pw) + 22, Y(ph / 2) - 3, n(ph), 11, AZUL, True)
        e0, e1 = pts[0][1], pts[3][1]
        xl = x0 - 14
        c.setLineWidth(0.4)
        for v, fim in ((0, X(pw)), (ph, X(pw)), (e0, X(0)), (e1, X(0))):
            c.line(xl - 4, Y(v), fim, Y(v))
        c.setLineWidth(0.7)
        for u, v in ((0, e0), (e0, e1), (e1, ph)):
            seta(c, xl, Y(u), xl, Y(v))
            txt(c, xl - 6, Y((u + v) / 2) - 3, n(v - u), 10, AZUL, True, "d")
    else:
        xl = x0 - (38 if lados["e"] else 14)
        seta(c, xl, Y(0), xl, Y(ph))
        txt(c, xl - 5, Y(ph / 2) - 4, n(ph), 11, AZUL, True, "d")
    c.setStrokeColor(CINZA)
    ym = Y(ph) + 9
    seta(c, X(pw / 2) - 40, ym, X(pw / 2) + 40, ym)
    txt(c, X(pw / 2), ym + 4, "veio", 8, CINZA, onde="c")

    y = yb - 30
    if abre:
        col = (50, 72, 235, 385, 480)
        for x, t in zip(col, ("", "Abertura", "Medidas", "Centro: da esquerda", "de baixo")):
            txt(c, x, y, t, 9, negrito=True)
        for i, a in enumerate(abre):
            y -= 13
            txt(c, col[0], y, "ABCDEFGH"[i], 9, VERM, True)
            med = {"furo": "furo Ø%s" % n(a[3]), "vao": "%s × %s, cantos retos", "rasgo": "%s × %s, pontas com raio " + n(min(a[3], a[4] if len(a) > 5 else 0) / 2),
                   "arco": "%s × %s, topo com raio " + n(a[3] / 2), "entalhe": "%s × %s, cantos retos"}[a[0]]
            if "%s" in med:
                med = med % (n(a[3]), n(a[4]))
            for x, t in zip(col[1:], (a[-1], med, n(a[1]), "aberta em baixo" if a[0] in ("arco", "entalhe") else n(a[2]))):
                txt(c, x, y, t, 9)
        y -= 16
    if p["forma"]:
        e = p["forma"][1] - p["forma"][0]
        txt(c, 50, y, "Cortar pela linha cheia. As medidas a azul já têm os %d mm a mais de cada lado." % FOLGA_PROA, 10, negrito=True)
        txt(c, 50, y - 14, "A linha tracejada não é para cortar. Mostra como a peça fica no fim, depois de nós a lixarmos", 9)
        txt(c, 50, y - 26, "à mão para acertar com as outras: comprimento %s, ponta larga %s, ponta estreita %s." % (n(p["w"]), n(p["h"]), n(e)), 9)
        y -= 41
    for t in p["notas"]:
        txt(c, 50, y, "• " + t, 9)
        y -= 13
    return y


def tabela(c, y, cab, linhas, col, passo=16):
    for x, t in zip(col, cab):
        txt(c, x, y, t, 9, negrito=True)
    c.setStrokeColor(HexColor("#bbbbbb"))
    c.setLineWidth(0.5)
    c.line(50, y - 5, W - 50, y - 5)
    for ln in linhas:
        y -= passo
        for k, (x, t) in enumerate(zip(col, ln)):
            txt(c, x, y, str(t), 9, negrito=k == 0)
        c.line(50, y - 5, W - 50, y - 5)
    return y - passo


def pagina_plano(c, arr, sobra):
    LW, LH = H, W                      # folha deitada
    c.setPageSize((LW, LH))
    esc = (LW - 76) / PLACA[0]
    x0, y0 = 46, LH - 84 - PLACA[1] * esc
    X, Y = (lambda v: x0 + v * esc), (lambda v: y0 + v * esc)
    txt(c, x0, LH - 38, "Plano da placa: 2500 × 1250 × 4 mm", 16, negrito=True)
    txt(c, x0, LH - 54, "Primeiro as %d tiras ao comprido, depois cada tira às peças. Já conta com %d mm para a lâmina entre peças e %d mm livres nas bordas."
        % (len(TIRAS), LAMINA, BORDA), 9.5)
    txt(c, x0, LH - 67, "É uma sugestão: pode arrumar de outra forma, desde que o veio fique ao comprido das peças, como nos desenhos.", 9.5)
    c.setStrokeColor(PRETO)
    c.setFillColor(HexColor("#f3f3f3"))
    c.setLineWidth(1.2)
    c.rect(x0, y0, PLACA[0] * esc, PLACA[1] * esc, fill=1, stroke=1)
    y = PLACA[1] - BORDA
    for i, (alto, _) in enumerate(TIRAS, 1):
        meio = Y(y - alto / 2)
        txt(c, x0 - 22, meio - 3, "%d" % i, 8.5, PRETO, True, "d")
        txt(c, x0 - 4, meio - 2.5, "%d" % alto, 7, AZUL, onde="d")
        y -= alto + LAMINA
        c.setStrokeColor(HexColor("#999999"))
        c.setLineWidth(0.4)
        c.line(x0, Y(y + LAMINA / 2), X(PLACA[0]), Y(y + LAMINA / 2))
    for _, x, yy, w, h, p, com in arr:
        px, py = (lambda v, x=x: X(x + v)), (lambda v, yy=yy: Y(yy + v))
        c.setLineWidth(0.6)
        c.setStrokeColor(LINHA)
        c.setFillColor(CORES[p["ref"][0]])
        poligono(c, [(px(a), py(b)) for a, b in corte(p)[2]])
        c.setLineWidth(0.5)
        if com:
            for a in p["abre"]:
                c.setStrokeColor(VERM)
                c.setFillColor(BRANCO)
                abertura(c, a, px, py, esc)
            for a in p["abre"]:
                r = a[3] / 2 * esc
                if p["ref"] == "TR4":
                    if a is p["abre"][-1]:
                        txt(c, px(a[1]) + r + 1.5, py(a[2]) - 1.6, "%d × Ø%s" % (len(p["abre"]), n(a[3])), 4.8, VERM, True)
                elif a[0] == "furo" and a[3] > 5:
                    txt(c, px(a[1]) + r + 1, py(a[2]) - 1.6, "Ø%s" % n(a[3]), 4.8, VERM, True)
                elif a[0] == "arco":
                    txt(c, px(a[1]), py(8), "%s×%s" % (n(a[3]), n(a[4])), 3.6, VERM, True, "c")
                elif a[0] in ("vao", "rasgo"):
                    t = "%s × %s" % (n(a[3]), n(a[4]))
                    if a[3] > 100:
                        txt(c, px(a[1]), py(a[2]) - 2.2, t, 6.5, VERM, True, "c")
                    elif larg(t, 4.6, True) < 2 * r - 1.5:
                        txt(c, px(a[1]), py(a[2]) - 1.6, t, 4.6, VERM, True, "c")
                    elif p["ref"] == "P8":
                        txt(c, px(31), py(8), t, 4.4, VERM, True, "c")
                    else:
                        txt(c, px(a[1]) + r + 1.2, py(a[2]) - 1.6, t, 4.8, VERM, True)
        wp, hp, ref, dim = w * esc, h * esc, p["ref"], "%s × %s" % (n(w), n(h))
        if com:                                        # nome no espaço livre
            sx, sy, tam, on = {"P3": (wp / 2 + 45, hp / 2 - 3, 9, "c"), "P4": (3, hp - 9, 8, "e"), "P5": (3, hp - 9, 8, "e"),
                               "P8": (2, hp - 4.2, 4.6, "e"), "P10": (wp / 2, 5.2 - 4, 4.6, "c"),
                               "TR4": (4, hp / 2 - 2.5, 7, "e"), "TR5": (3, hp / 2 - 2.5, 7, "e"),
                               "J4": (wp / 2, hp - 3.6, 3.9, "c")}[ref]
            if ref == "P3":
                sx, sy = px(385) - px(0), py(40) - py(0)
            txt(c, px(0) + sx, py(0) + sy, ref, tam, PRETO, True, on)
        elif wp > 45 and hp > 20:
            tx = px(w * (0.62 if p["forma"] else 0.5))
            txt(c, tx, py(h / 2) + 0.5, ref, 9, PRETO, True, "c")
            if p["forma"]:
                txt(c, tx, py(h / 2) - 7, "ver folha", 5.5, onde="c")
            else:
                txt(c, tx, py(h / 2) - 7.5, dim, 6.5, onde="c")
        elif wp > 40:
            txt(c, px(w / 2), py(h / 2) - 2.3, "%s  %s" % (ref, dim), min(6.5, hp * 0.75), PRETO, True, "c")
        else:
            txt(c, px(w / 2), py(h / 2) - 1.8, ref, min(5.4, hp * 0.8), PRETO, True, "c")
    txt(c, X(PLACA[0] / 2), Y(sobra / 2) + 2, "Sobra: cerca de %d × %d mm. Guardar e devolver." % (PLACA[0], sobra), 11, CINZA, True, "c")
    c.setStrokeColor(CINZA)
    seta(c, X(PLACA[0] / 2) - 70, Y(sobra / 2) - 14, X(PLACA[0] / 2) + 70, Y(sobra / 2) - 14)
    txt(c, X(PLACA[0] / 2), Y(sobra / 2) - 26, "veio da madeira, ao comprido da placa", 8.5, CINZA, onde="c")
    txt(c, x0, y0 - 14, "Números à esquerda: a tira (1 a %d) e, a azul, a largura dela. A vermelho: furos e aberturas, com a medida. A posição de cada furo está na folha da peça."
        % len(TIRAS), 8.5)


def pagina_ordem(c, arr):
    txt(c, 50, H - 55, "Ordem de corte", 16, negrito=True)
    por_ref = {p["ref"]: p for p in PECAS}
    linhas = []
    for i, (alto, itens) in enumerate(TIRAS, 1):
        partes = []
        for ref, q in itens:
            w, h = corte(por_ref[ref])[:2]
            partes.append("%d × %s (%s%s)" % (q, ref, n(w), "" if h == alto else " × %s" % n(h)))
        linhas.append((i, alto, partes))
    y = H - 80
    for x, t in ((50, "Tira"), (85, "Largura"), (135, "Peças, da esquerda para a direita (comprimento × largura)")):
        txt(c, x, y, t, 9, negrito=True)
    c.setStrokeColor(HexColor("#bbbbbb"))
    c.setLineWidth(0.5)
    c.line(50, y - 5, W - 50, y - 5)
    for i, alto, partes in linhas:
        y -= 17
        txt(c, 50, y, str(i), 9, negrito=True)
        txt(c, 85, y, "%d mm" % alto, 9)
        x = 135
        for k, t in enumerate(partes):
            t += "," if k < len(partes) - 1 else ""
            if x + larg(t, 9) > W - 50:
                x, y = 135, y - 12
            txt(c, x, y, t, 9)
            x += larg(t + "  ", 9)
        c.line(50, y - 5, W - 50, y - 5)
    txt(c, 50, y - 19, "Só com um número: a peça tem a largura da tira. Com dois: é mais estreita, falta acertar a largura.", 9)

    y -= 62
    txt(c, 50, y, "Como ler os desenhos", 16, negrito=True)
    # 1. linha cheia e tracejado
    y -= 24
    x1, t1 = 66, y - 78
    c.setLineWidth(1.4)
    c.setStrokeColor(LINHA)
    c.setFillColor(MAD)
    poligono(c, [(x1, t1 + 26), (x1 + 120, t1), (x1 + 120, t1 + 72), (x1, t1 + 46)])
    c.setLineWidth(0.8)
    c.setStrokeColor(CINZA)
    c.setDash(4, 3)
    poligono(c, [(x1 + 8, t1 + 32), (x1 + 112, t1 + 10), (x1 + 112, t1 + 62), (x1 + 8, t1 + 40)], fill=0)
    c.setDash()
    tx = 225
    txt(c, tx, y - 12, "Linha cheia: cortar por aqui.", 10, negrito=True)
    txt(c, tx, y - 27, "Linha tracejada: não cortar.", 10, negrito=True)
    for k, t in enumerate(("Só aparece nas peças da proa (P12, P13 e P14). Estas cortam-se %d mm" % FOLGA_PROA, "maiores de cada lado, e nós lixamo-las à mão até ao tracejado, para",
                           "encaixarem umas nas outras. As medidas a azul já contam com isso.")):
        txt(c, tx, y - 41 - 12 * k, t, 9)
    # 2. furo
    y -= 118
    x1, t1 = 66, y - 84
    c.setLineWidth(1)
    c.setStrokeColor(LINHA)
    c.setFillColor(MAD)
    c.rect(x1, t1, 120, 78, fill=1, stroke=1)
    cx, cy = x1 + 52, t1 + 44
    c.setFillColor(BRANCO)
    c.setStrokeColor(VERM)
    c.circle(cx, cy, 11, fill=1, stroke=1)
    c.setLineWidth(0.5)
    c.line(cx - 3, cy, cx + 3, cy)
    c.line(cx, cy - 3, cx, cy + 3)
    c.setStrokeColor(HexColor("#7f9cc4"))
    c.setLineWidth(0.45)
    c.line(cx, cy, cx, t1 - 8)
    c.line(cx, cy, x1 - 6, cy)
    txt(c, cx + 14, cy + 3, "A  Ø25", 9, VERM, True)
    txt(c, cx, t1 - 17, "58", 9, AZUL, onde="c")
    txt(c, x1 - 8, cy - 3, "22", 9, AZUL, onde="d")
    txt(c, tx, y - 14, "Furos e aberturas, a vermelho.", 10, negrito=True)
    for k, t in enumerate(("Ø25 é o diâmetro. Os números finos a azul dizem onde fica o centro:", "o de baixo conta-se desde a borda esquerda, o do lado desde a borda",
                           "de baixo. Neste exemplo, 58 para a direita e 22 para cima.", "\"60 × 24, pontas com raio 12\" é um rasgo com as duas pontas redondas:",
                           "60 é o comprimento total, de ponta a ponta.")):
        txt(c, tx, y - 29 - 12 * k, t, 9)


def pdf(destino):
    arr, sobra = plano()
    nd = math.ceil(len(PECAS) / 2)
    c = canvas.Canvas(destino, pagesize=A4, invariant=1)
    c.setTitle("SAILSAFE — Corte da madeira %s" % REVISAO)
    pag = [0]

    def rodape(largura=W):
        pag[0] += 1
        txt(c, 50, 24, "SAILSAFE · corte da madeira %s · %s · contam os números, não a escala do desenho" % (REVISAO, DATA), 8, CINZA)
        txt(c, largura - 50, 24, "%d / %d" % (pag[0], nd + 3), 8, CINZA, onde="d")
        c.showPage()

    txt(c, 50, H - 58, "SAILSAFE — Corte da madeira", 20, negrito=True)
    txt(c, 50, H - 75, "Revisão %s, %s. Substitui todas as anteriores." % (REVISAO, DATA), 10, CINZA)
    y = H - 98
    for a, b in (("Material:", "1 placa de contraplacado de okoumé, 2500 × 1250 × 4 mm. Todas as peças saem dela."),
                 ("Trabalho:", "só cortar e furar. Entregar as peças soltas, sem colar nem montar."),
                 ("Quantidades:", "são o total a cortar, %d peças." % sum(p["qtd"] for p in PECAS)),
                 ("Marcar:", "escrever a lápis o nome em cada peça (P1, TR3...), porque há muitas parecidas."),
                 ("Medidas:", "sempre em mm.")):
        txt(c, 50, y, a, 10, negrito=True)
        txt(c, 122, y, b, 10)
        y -= 15
    linhas = []
    for i, p in enumerate(PECAS):
        d = ""
        if p["abre"]:
            d = "%d" % len(p["abre"]) + (", só em %d peça%s" % (p["sub"][0], "s" * (p["sub"][0] > 1)) if p["sub"] else "")
        linhas.append((p["ref"], p["nome"], p["qtd"], medidas(p), d, 4 + i // 2))
    tabela(c, y - 12, ("Peça", "Nome", "Qtd", "Medidas", "Aberturas", "Folha"), linhas, (50, 85, 264, 288, 442, 522))
    rodape()
    pagina_plano(c, arr, sobra)
    rodape(H)
    c.setPageSize(A4)
    pagina_ordem(c, arr)
    rodape()
    for i in range(0, len(PECAS), 2):
        fundos = [desenho(c, PECAS[i], H - 20)]
        assert fundos[0] > H / 2 - 22, (PECAS[i]["ref"], fundos)
        if i + 1 < len(PECAS):
            f = desenho(c, PECAS[i + 1], H / 2 - 5)
            assert f > 24, (PECAS[i + 1]["ref"], f)
        rodape()
    c.save()


def tabela_csv(destino):
    with open(destino, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["Peca", "Comprimento mm", "Largura max mm", "Espessura mm", "Detalhes"])
        for p in PECAS:
            for i in range(1, p["qtd"] + 1):
                d = []
                if p["abre"] and (not p["sub"] or i <= p["sub"][0]):
                    d += ["%s, %s, centro (%s | %s)" % (a[-1], texto_abertura(a), n(a[1]), n(a[2]))
                          for a in p["abre"]]
                elif p["sub"]:
                    d.append("lisa")
                if p["forma"]:
                    d.append("%s, já com 3 mm a mais de cada lado" % medidas(p).split(",")[0])
                if COLAR in p["notas"]:
                    d.append("colar 2 a 2 = 8 mm")
                w.writerow(["%s_%02d" % (p["ref"], i), "%g" % corte(p)[0], "%g" % corte(p)[1], 4, "; ".join(d)])


if __name__ == "__main__":
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "madeira_corte_4mm")
    pdf(os.path.join(pasta, "01_Corte_para_o_carpinteiro_%s.pdf" % REVISAO))
    tabela_csv(os.path.join(pasta, "03_Conferencia_4mm.csv"))
    print("escrito em", pasta)
