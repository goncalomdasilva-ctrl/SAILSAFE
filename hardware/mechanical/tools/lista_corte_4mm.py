#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lista de corte de 4 mm para o carpinteiro: escreve o PDF e o CSV.

As duas saídas vêm da mesma tabela, para não poderem discordar. O modelo 3D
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
    from reportlab.pdfgen import canvas
except ImportError:            # o modelo 3D só precisa da tabela, não do PDF
    canvas, A4 = None, (0, 0)

    def HexColor(_):
        return None

DATA = "23.12.2026"
REVISAO = "R4"

ESP_FUNDO = 4.0            # contraplacado do fundo
MOTOR = 24.0               # diâmetro da ponta do motor, que tem 5 mm livres
CAMISA = 32.0              # diâmetro da camisa de água (medido)
BICO = 7.0                 # quanto o bico da frente sai da camisa (tirado de uma foto, cerca de)

FURO_MOTOR = MOTOR + 1                     # P4: folga para o verniz
EIXO = ESP_FUNDO + CAMISA / 2 + 2          # altura do veio: a camisa passa 2 mm acima do fundo
ARCO = (CAMISA + 4, EIXO + CAMISA / 2 + BICO + 5 - ESP_FUNDO)     # P5: largura, altura


# Tampa por fora da popa, sobre a zona aberta do veio do jato (medidas por dentro)
T_COMP, T_LARG, T_ALT = 40, 34, 32         # jato: cerca de 32 de largo e 30 de alto


# Aberturas, medidas do canto inferior esquerdo da peça até ao CENTRO:
#   ("furo", x, y, diâmetro) | ("rasgo", x, y, larg, alt) | ("vao", x, y, larg, alt)
# | ("arco", x, y, larg, alt)
# | ("entalhe", x, y, larg, alt)
# rasgo = pontas redondas; vão = cantos retos; arco = aberto na borda de baixo, topo redondo;
# entalhe = aberto na borda de baixo, cantos retos.
def peca(ref, nome, qtd, w, h, *, abre=(), forma=None, area=None, notas=(),
         detalhe="", esq=None, baixo=None, sub=None):
    return dict(ref=ref, nome=nome, qtd=qtd, w=w, h=h, abre=list(abre), forma=forma,
                area=area, notas=list(notas), detalhe=detalhe, esq=esq, baixo=baixo,
                sub=sub)


def tubos(w, y0):
    return [("furo", w / 2 - 20, 70 - y0, 8, "tubo de refrigeração"),
            ("furo", w / 2 + 20, 70 - y0, 8, "tubo de refrigeração")]


MARGEM = "Cortar com +3 mm em cada lado."
COLAR = "Peças soltas de 4 mm: cortar todas, sem colar."      # nós é que as colamos 2 a 2

PECAS = [
    peca("P1", "Pele lateral", 4, 600, 146),
    peca("P2", "Pele do fundo", 2, 600, 108, notas=["Lisa, sem aberturas."]),
    peca("P3", "Pele do convés", 2, 600, 108, esq="lado da proa", baixo="lado de dentro do barco",
         abre=[("vao", 141, 60, 155, 55, "escotilha da bateria"),
               ("vao", 492.5, 54, 155, 55, "escotilha do motor"),
               ("rasgo", 285, 22, 16, 30, "cabos para a caixa"),
               ("rasgo", 326, 82, 16, 30, "chave de corte (loop key)")],
         notas=["As duas são iguais. Não fazer uma espelhada."]),
    peca("P4", "Pele da popa", 2, 116, 146,
         abre=[("furo", 58, EIXO, FURO_MOTOR, "ponta do motor")] + tubos(116, 0)),
    peca("P5", "Reforço da popa", 4, 108, 138,
         abre=[("arco", 54, ARCO[1] / 2, *ARCO, "camisa de água do motor")] + tubos(108, ESP_FUNDO),
         notas=[COLAR, "A abertura A é aberta em baixo e tem o topo redondo (meia volta com raio %g)." % (ARCO[0] / 2),
                "Os furos B e C têm de coincidir com os da P4.",
                "Se der, cortar as 4 empilhadas, para ficarem iguais."]),
    peca("P6", "Fundo do alojamento", 2, 173, 70),
    peca("P7", "Parede comprida do alojamento", 4, 173, 62),
    peca("P8", "Parede curta do alojamento", 4, 62, 62, sub=(2, "com abertura", "lisas"),
         abre=[("rasgo", 31, 38, 36, 22, "cabos da bateria")],
         notas=["2 peças com a abertura e 2 lisas."]),
    peca("P9", "Tampa da escotilha", 4, 185, 85,
         notas=["Lisa, sem furos."]),
    peca("P10", "Aro da escotilha", 4, 185, 85, abre=[("vao", 92.5, 42.5, 155, 55, "vazado ao centro")]),
    peca("P12", "Proa, face de cima", 2, 202.2, 116, forma=(55.5, 60.5), notas=[MARGEM],
         esq="ponta estreita (5 mm, ao centro)"),
    peca("P13", "Proa, face de baixo", 2, 201.2, 116, forma=(55.5, 60.5), notas=[MARGEM],
         esq="ponta estreita (5 mm, ao centro)"),
    peca("P14", "Proa, face lateral", 4, 207.6, 146, forma=(22, 116), notas=[MARGEM],
         esq="ponta estreita (94 mm; 22 em baixo, 30 em cima)"),
    peca("TR1", "Travessa da frente e de trás, face", 8, 334, 40, notas=[COLAR]),
    peca("TR2", "Travessa da frente e de trás, cima / baixo", 8, 334, 29, notas=[COLAR]),
    peca("TR3", "Travessa da frente e de trás, topo", 8, 45, 40, notas=[COLAR]),
    peca("TR4", "Travessa do meio, face", 2, 342, 40, sub=(1, "com abertura", "lisa"),
         abre=[("rasgo", 171, 20, 60, 24, "cabos para a caixa estanque")],
         notas=["1 peça com a abertura e 1 lisa."]),
    peca("TR5", "Travessa do meio, cima / baixo", 2, 342, 37, sub=(1, "com aberturas", "lisa"),
         abre=[("rasgo", 86, 18.5, 30, 16, "cabos do casco"),
               ("rasgo", 256, 18.5, 30, 16, "cabos do casco")],
         notas=["1 peça com as aberturas e 1 lisa."]),
    peca("TR6", "Travessa do meio, topo", 2, 45, 40),
    peca("J1", "Tampa do jato, lado", 4, T_COMP, T_ALT),
    peca("J2", "Tampa do jato, cima", 2, T_COMP, T_LARG + 8),
    peca("J3", "Tampa do jato, trás", 2, T_LARG, T_ALT,
         notas=["Lisa, sem recortes."]),
    peca("J4", "Tampa do jato, aro", 2, T_LARG + 32, T_ALT + 16,
         abre=[("entalhe", T_LARG / 2 + 16, T_ALT / 2 + 2, T_LARG + 8, T_ALT + 4, "encaixe da tampa")]
         + [("furo", x, y, 3, "parafuso") for x in (6, T_LARG + 26) for y in (12, 36)],
         notas=["A abertura A é aberta em baixo."]),
]

RIPAS = [
    ("Longarina de ré", "Longarina_re", 2, "170 × 20 × 10", (170, 20, 10), ""),
    ("Longarina de proa", "Longarina_proa", 2, "45 × 20 × 10", (45, 20, 10), ""),
    ("Calço", "Calco", 4, "24 × 20 × 6", (24, 20, 6), ""),
    ("Ripa de retenção", "Retencao", 2, "160 × 20 × 6", (160, 20, 6), ""),
    ("Moldura das tampas, comprida", "Moldura_longa", 8, "153 × 8 × 8", (153, 8, 8), ""),
    ("Moldura das tampas, curta", "Moldura_curta", 8, "37 × 8 × 8", (37, 8, 8), ""),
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


def medidas(p):
    if p["forma"]:
        a, b = p["forma"]
        return "Trapézio %s / %s, comprimento %s" % (n(p["h"]), n(b - a), n(p["w"]))
    return "%s × %s" % (n(p["w"]), n(p["h"]))


# ---------------------------------------------------------------------- PDF --
AZUL, CINZA, VERM = HexColor("#1f3a5f"), HexColor("#666666"), HexColor("#b3261e")
MAD, LINHA = HexColor("#e9d2a6"), HexColor("#6b4f2a")
W, H = A4


def seta(c, x0, y0, x1, y1):
    c.line(x0, y0, x1, y1)
    ang = math.atan2(y1 - y0, x1 - x0)
    for (x, y, s) in ((x0, y0, 1), (x1, y1, -1)):
        for d in (0.4, -0.4):
            c.line(x, y, x + s * 5 * math.cos(ang + d), y + s * 5 * math.sin(ang + d))


def desenho(c, p, topo):
    """Meia página por peça. topo = y do topo da meia página."""
    c.setFillColor(HexColor("#111111"))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, topo - 30, "%s — %s" % (p["ref"], p["nome"]))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, topo - 47, "Quantidade: %d      Espessura: 4 mm      Medidas em mm" % p["qtd"])
    abre = p["abre"]
    alt = 175 if len(abre) > 2 else 190
    esc = min(400.0 / p["w"], alt / p["h"], 3.2 if p["w"] < 70 else 2.2)
    x0, y0 = (W - p["w"] * esc) / 2 + 15, topo - 92 - p["h"] * esc
    X, Y = (lambda v: x0 + v * esc), (lambda v: y0 + v * esc)

    c.setLineWidth(1)
    c.setStrokeColor(LINHA)
    c.setFillColor(MAD)
    path = c.beginPath()
    for i, (a, b) in enumerate(contorno(p)):
        (path.moveTo if i == 0 else path.lineTo)(X(a), Y(b))
    path.close()
    c.drawPath(path, fill=1, stroke=1)

    c.setFillColor(HexColor("#ffffff"))
    c.setStrokeColor(VERM)
    for i, a in enumerate(abre):
        if a[0] == "furo":
            c.circle(X(a[1]), Y(a[2]), a[3] / 2 * esc, fill=1, stroke=1)
        elif a[0] == "arco":
            r, topo_y = a[3] / 2 * esc, Y(a[4])
            arco = c.beginPath()
            arco.moveTo(X(a[1]) - r, Y(0) - 1)
            arco.lineTo(X(a[1]) - r, topo_y - r)
            arco.arcTo(X(a[1]) - r, topo_y - 2 * r, X(a[1]) + r, topo_y, 180, -180)
            arco.lineTo(X(a[1]) + r, Y(0) - 1)
            c.drawPath(arco, fill=1, stroke=1)
        elif a[0] == "entalhe":
            r, topo_y = a[3] / 2 * esc, Y(a[4])
            ent = c.beginPath()
            ent.moveTo(X(a[1]) - r, Y(0) - 1)
            ent.lineTo(X(a[1]) - r, topo_y)
            ent.lineTo(X(a[1]) + r, topo_y)
            ent.lineTo(X(a[1]) + r, Y(0) - 1)
            c.drawPath(ent, fill=1, stroke=1)
        else:
            w, h = a[3] * esc, a[4] * esc
            r = min(w, h) / 2 if a[0] == "rasgo" else 0
            c.roundRect(X(a[1]) - w / 2, Y(a[2]) - h / 2, w, h, r, fill=1, stroke=1)
    # letras, ao lado das aberturas pequenas e dentro das grandes
    c.setFillColor(VERM)
    c.setFont("Helvetica-Bold", 10)
    for i, a in enumerate(abre):
        meia = (a[3] / 2) * esc
        dentro = min(a[3], a[4] if len(a) > 5 else a[3]) * esc > 16
        c.drawCentredString(X(a[1]) if dentro else X(a[1]) + meia + 7, Y(a[2]) - 3.5, "ABCDEFGH"[i])

    c.setStrokeColor(AZUL)
    c.setFillColor(AZUL)
    c.setLineWidth(0.7)
    c.setFont("Helvetica-Bold", 10)
    yb, xl = y0 - 18, x0 - 18
    seta(c, X(0), yb, X(p["w"]), yb)
    c.drawCentredString(X(p["w"] / 2), yb - 13, n(p["w"]))
    if p["forma"]:
        xr = X(p["w"]) + 18
        seta(c, xr, Y(0), xr, Y(p["h"]))
        c.drawString(xr + 6, Y(p["h"] / 2) - 3, n(p["h"]))
    else:
        seta(c, xl, Y(0), xl, Y(p["h"]))
        c.drawRightString(xl - 6, Y(p["h"] / 2) - 3, n(p["h"]))
    c.setFillColor(CINZA)
    c.setStrokeColor(CINZA)
    c.setFont("Helvetica", 8)
    ym = Y(p["h"]) + 12
    seta(c, X(p["w"] / 2) - 45, ym, X(p["w"] / 2) + 45, ym)
    c.drawCentredString(X(p["w"] / 2), ym + 4, "veio")
    if p["esq"]:
        c.drawString(X(0), ym + (16 if p["w"] * esc < 390 else 4), "« " + p["esq"])
    if p["baixo"]:
        c.drawString(X(0), y0 - 11, p["baixo"])

    y = yb - 32
    if abre:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(HexColor("#111111"))
        col = (50, 72, 235, 345, 445)
        for x, t in zip(col, ("", "Abertura", "Medidas", "Centro, da esquerda", "Centro, de baixo")):
            c.drawString(x, y, t)
        c.setFont("Helvetica", 9)
        for i, a in enumerate(abre):
            y -= 13
            c.setFillColor(VERM)
            c.drawString(col[0], y, "ABCDEFGH"[i])
            c.setFillColor(HexColor("#111111"))
            c.drawString(col[1], y, a[-1])
            med = texto_abertura(a).replace(", pontas redondas", " (redondo)").replace(", topo redondo", " (arco)").replace(", aberto em baixo", "")
            for x, t in zip(col[2:], (med, n(a[1]), n(a[2]))):
                c.drawString(x, y, t)
        y -= 16
    c.setFont("Helvetica", 9)
    c.setFillColor(HexColor("#111111"))
    for t in p["notas"]:
        c.drawString(50, y, "• " + t)
        y -= 13


def tabela(c, y, cab, linhas, col, dir_=()):
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(HexColor("#111111"))
    for x, t in zip(col, cab):
        c.drawString(x, y, t)
    c.setStrokeColor(HexColor("#bbbbbb"))
    c.setLineWidth(0.5)
    c.line(50, y - 5, W - 50, y - 5)
    c.setFont("Helvetica", 9)
    for ln in linhas:
        y -= 17
        for x, t in zip(col, ln):
            c.drawString(x, y, str(t))
        c.line(50, y - 5, W - 50, y - 5)
    return y - 17


def pdf(destino):
    total = sum(area(p, False) * p["qtd"] for p in PECAS) / 1e6
    nd = math.ceil(len(PECAS) / 2)
    c = canvas.Canvas(destino, pagesize=A4, invariant=1)
    c.setTitle("SAILSAFE — Lista de corte 4 mm %s" % REVISAO)
    pag = [0]

    def rodape():
        pag[0] += 1
        c.setFont("Helvetica", 8)
        c.setFillColor(CINZA)
        c.drawString(50, 28, "SAILSAFE · lista de corte %s · %s · seguir as cotas, não a escala" % (REVISAO, DATA))
        c.drawRightString(W - 50, 28, "%d / %d" % (pag[0], nd + 1))
        c.showPage()

    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, H - 60, "SAILSAFE — Lista de corte")
    c.setFont("Helvetica", 10)
    c.setFillColor(CINZA)
    c.drawString(50, H - 78, "Revisão %s, %s. Substitui a de 11.12.2026. Medidas em mm." % (REVISAO, DATA))
    c.setFillColor(HexColor("#111111"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, H - 98, "Só cortar e furar. As peças são entregues soltas: não colar nem montar.")
    y = H - 124
    c.setFillColor(HexColor("#111111"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Contraplacado marítimo de okoumé, 4 mm")
    linhas = []
    for p in PECAS:
        q = [a for a in p["abre"]]
        d = ""
        if q:
            d = "%d por peça" % len(q)
            if p["sub"]:
                d = "só em %d" % p["sub"][0]
        linhas.append((p["ref"], p["nome"], p["qtd"], medidas(p), d))
    y = tabela(c, y - 20, ("Peça", "Nome", "Qtd", "Medidas", "Aberturas"), linhas, (50, 85, 285, 315, 465))
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "%d peças, cerca de %s m². Placas: 1 de 100 × 100 cm e 1 de 100 × 75 cm."
                 % (sum(p["qtd"] for p in PECAS), ("%.2f" % total).replace(".", ",")))
    c.drawString(50, y - 13, "As quantidades são o total a cortar.")
    y -= 42
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Ripas de madeira maciça")
    tabela(c, y - 20, ("Peça", "Qtd", "Medidas", "Nota"),
           [(r[0], r[2], r[3], r[5]) for r in RIPAS], (50, 235, 285, 400))
    rodape()
    for i in range(0, len(PECAS), 2):
        desenho(c, PECAS[i], H - 20)
        if i + 1 < len(PECAS):
            desenho(c, PECAS[i + 1], H / 2 - 5)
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
                    d.append("%s; cortar +3 mm por aresta" % medidas(p).split(",")[0])
                if COLAR in p["notas"]:
                    d.append("colar 2 a 2 = 8 mm")
                w.writerow(["%s_%02d" % (p["ref"], i), "%g" % p["w"], "%g" % p["h"], 4, "; ".join(d)])
        for r in RIPAS:
            for i in range(1, r[2] + 1):
                w.writerow(["%s_%02d" % (r[1], i), *r[4], r[5]])


if __name__ == "__main__":
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "madeira_corte_4mm")
    pdf(os.path.join(pasta, "01_Lista_de_corte_4mm_%s.pdf" % REVISAO))
    tabela_csv(os.path.join(pasta, "03_Conferencia_4mm.csv"))
    print("escrito em", pasta)
