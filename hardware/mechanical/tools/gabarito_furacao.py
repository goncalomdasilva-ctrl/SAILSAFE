#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gabarito para furar a caixa estanque, em tamanho real: duas folhas A4, frente e trás.

Os furos vêm de caixa_ip66.py e de pecas_impressas.py, os mesmos que o modelo 3D usa.

Uso:  python3 tools/gabarito_furacao.py [pasta]     (por omissão eletronica_v1/imprimir)
Requer: reportlab, cadquery
"""
import os
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caixa_ip66 as cx  # noqa: E402
import pecas_impressas as im  # noqa: E402
from lista_corte_4mm import AZUL, CINZA, DATA, PRETO, VERM, espalha, n, seta, txt  # noqa: E402

NOME = "gabarito_furacao_caixa_IP66_A4.pdf"
XC, Y0 = A4[0] / 2 + 4 * mm, 104 * mm       # meio da face e fundo da caixa, na folha
FINA, LEVE = HexColor("#7f9cc4"), HexColor("#f3f3f1")
T_MADEIRA = 36.0                            # as travessas tapam a caixa até esta altura


def px(v):
    return XC + v * mm


def py(v):
    return Y0 + v * mm


def regua(c, x, y, em_pe=False):
    """régua de 100 mm, para confirmar a escala da impressão"""
    c.setStrokeColor(PRETO)
    c.setLineWidth(.8)
    for i in range(0, 101, 5):
        t = (4 if i % 50 == 0 else 2.6 if i % 10 == 0 else 1.5) * mm
        if em_pe:
            c.line(x, y + i * mm, x + t, y + i * mm)
        else:
            c.line(x + i * mm, y, x + i * mm, y + t)
    c.line(x, y, *((x, y + 100 * mm) if em_pe else (x + 100 * mm, y)))
    if em_pe:
        txt(c, x + 1 * mm, y + 102 * mm, "100 mm", 8, onde="c")
    else:
        txt(c, x + 102 * mm, y + .5 * mm, "100 mm", 8)


def folha(c, titulo, folha_n, furos, notas, extra=None):
    """furos: (ao través, altura, diâmetro); ao través conta-se do meio, positivo para a direita de quem olha"""
    txt(c, 18 * mm, A4[1] - 19 * mm, titulo, 15, negrito=True)
    txt(c, 18 * mm, A4[1] - 25.5 * mm, "Gabarito da caixa estanque, visto de fora, em tamanho real. Imprimir a 100 %, sem ajustar à página.", 9.5)
    regua(c, 18 * mm, A4[1] - 42 * mm)
    txt(c, 18 * mm, A4[1] - 34.5 * mm, "Confirma as duas réguas com uma régua verdadeira antes de furar.", 8.5, CINZA)
    regua(c, 9 * mm, Y0, True)
    # contorno da face: parede, aba e tampa
    c.setLineWidth(1)
    c.setStrokeColor(PRETO)
    a, b = cx.BASE[1] / 2, cx.meia(cx.ABA_H[0])[1]
    g = c.beginPath()
    g.moveTo(px(-a), py(0))
    for x, y in ((a, 0), (b, cx.ABA_H[0]), (-b, cx.ABA_H[0])):
        g.lineTo(px(x), py(y))
    g.close()
    c.setFillColor(HexColor("#ffffff"))
    c.drawPath(g, fill=1, stroke=1)
    c.setFillColor(LEVE)
    m = cx.ABA[1] / 2
    c.rect(px(-m), py(cx.ABA_H[0]), 2 * m * mm, (cx.TAMPA_H - cx.ABA_H[0]) * mm, fill=1, stroke=1)
    c.rect(px(-m + 3), py(cx.TAMPA_H), (2 * m - 6) * mm, (cx.ALTURA - cx.TAMPA_H) * mm, fill=1, stroke=1)
    txt(c, XC, py(91) - 3, "tampa", 9, CINZA, onde="c")
    txt(c, XC, py(74) - 3, "aba da caixa: começa a %s mm do fundo" % n(cx.ABA_H[0]), 9, CINZA, onde="c")
    # o que a madeira tapa
    k = cx.meia(T_MADEIRA)[1]
    c.setFillColor(HexColor("#f3e6cb"))
    c.setStrokeColor(HexColor("#c9ae7c"))
    c.setLineWidth(.5)
    g = c.beginPath()
    g.moveTo(px(-a), py(0))
    for x, y in ((a, 0), (k, T_MADEIRA), (-k, T_MADEIRA)):
        g.lineTo(px(x), py(y))
    g.close()
    c.drawPath(g, fill=1, stroke=1)
    if extra:
        extra(c)
    # linha do meio e linha de corte
    c.setStrokeColor(CINZA)
    c.setLineWidth(.4)
    c.setDash(6, 2)
    c.line(XC, py(-3), XC, py(cx.ABA_H[0]))
    c.setDash()
    txt(c, XC, py(-6.5), "meio da face", 8, CINZA, onde="c")
    c.setStrokeColor(PRETO)
    c.setLineWidth(1.2)
    c.line(17 * mm, Y0, A4[0] - 8 * mm, Y0)
    txt(c, 17 * mm, py(-4), "CORTAR A FOLHA POR ESTA LINHA", 8, negrito=True)
    # cotas: alturas à esquerda, distâncias ao meio por baixo da aba
    c.setLineWidth(.45)
    for lado, borda in ((-1, px(-m)), (1, px(m))):
        cs = [f for f in furos if (f[0] < 0) == (lado < 0)]
        ys = espalha({py(f[1]) for f in cs}, 11)
        for h in {f[1] for f in cs}:
            perto = lado * max(lado * f[0] for f in cs if f[1] == h)
            c.setStrokeColor(FINA)
            c.line(px(perto), py(h), borda + lado * 2, py(h))
            c.line(borda + lado * 2, py(h), borda + lado * 7, ys[py(h)])
            txt(c, borda + lado * 9, ys[py(h)] - 3, n(h), 10, AZUL, True, "d" if lado < 0 else "e")
    # furos
    for x, h, d in furos:
        c.setStrokeColor(VERM)
        c.setFillColor(HexColor("#ffffff"))
        c.setLineWidth(1)
        c.circle(px(x), py(h), d / 2 * mm, fill=1, stroke=1)
        c.setLineWidth(.5)
        r = min(3, d * .45)
        c.line(px(x - r), py(h), px(x + r), py(h))
        c.line(px(x), py(h - r), px(x), py(h + r))
        if d == cx.D_LENTE:
            nome(c, x, h - 5.5, "lente Ø%s" % n(d))
    y = py(-13)
    for i, t in enumerate(notas, 1):
        for j, linha in enumerate(t):
            if not j:
                txt(c, 18 * mm, y, "%d." % i, 10, negrito=True)
            txt(c, 24 * mm, y, linha, 10)
            y -= 4.9 * mm
        y -= 1.1 * mm
    assert y > 12 * mm, "as notas não cabem"
    txt(c, 18 * mm, 9 * mm, "SAILSAFE · gabarito da caixa · %s · folha %d de 2" % (DATA, folha_n), 8, CINZA)
    c.showPage()


def nome(c, x, h, t, onde="c"):
    txt(c, px(x), py(h) - 3, t, 8.5, VERM, True, onde)


def ao_meio(c, xs, h, hs):
    """distância de cada furo à linha do meio, medida à altura h"""
    for x, h0 in zip(xs, hs):
        c.setStrokeColor(FINA)
        c.setLineWidth(.45)
        c.line(px(x), py(h0), px(x), py(h - 1.5 if h0 > h else h + 1.5))
        c.setStrokeColor(AZUL)
        c.setLineWidth(.6)
        seta(c, px(0), py(h), px(x), py(h))
        txt(c, px(x / 2), py(h) + 2.5, n(abs(x)), 9.5, AZUL, True, "c")


def frente(c):
    L = im.LENTE_Y
    furos = [(0, L, cx.D_LENTE)] + [(x, L + y, 3.2) for x, y in im.PARAF]

    def extra(c):
        c.setStrokeColor(HexColor("#d9691c"))
        c.setLineWidth(.8)
        c.setDash(3, 2)
        w, h = im.ARO
        c.roundRect(px(-w / 2), py(L + im.ARO_C - h / 2), w * mm, h * mm, im.R_ARO * mm, fill=0, stroke=1)
        c.setDash()
        txt(c, px(-w / 2 - 2), py(47), "aro impresso", 8.5, HexColor("#d9691c"), True, "d")
        x = im.PARAF[1][0]
        ao_meio(c, (-x, x), 27, (L + im.PARAF[2][1],) * 2)
        txt(c, px(-cx.BASE[1] / 2 + 3), py(4), "por trás da travessa da frente, até 36 mm", 8.5, HexColor("#8a6d3b"))
        nome(c, im.ARO[0] / 2 + 2, 46, "4 furos Ø3,2", "e")
    folha(c, "1. Frente da caixa (lado da proa)", 1, furos, [
        ["Pousa a caixa numa mesa, sem nada dentro. Encosta a folha à face da frente, com a borda cortada", "na mesa e a linha do meio ao meio da caixa. Prende com fita."],
        ["Confirma que a aba da caixa real fica à altura do desenho. Se ficar mais abaixo, corta essa diferença", "em baixo na folha, para tudo descer por igual: o aro não pode bater na aba."],
        ["Marca os 5 centros com um prego. Primeiro broca de 3 em todos, devagar."],
        ["Lente: broca escalonada até Ø%s. Parafusos: 4 furos de Ø3,2, a %s de largo e %s de alto entre centros." % (n(cx.D_LENTE), n(2 * im.PARAF[1][0]), n(im.PARAF[0][1] - im.PARAF[2][1]))],
        ["Mede a espessura da parede no furo da lente. O suporte da câmara conta com %s mm. Se for mais fina," % n(cx.PAREDE), "mete anilhas M3 entre a parede e o suporte até dar %s mm, para a lente não tocar no acrílico." % n(cx.PAREDE)],
    ], extra)


def tras(c):
    (b0, hb, db), (b1, _, _) = cx.BUCINS
    a, s = cx.ANTENA, cx.INTERRUPTOR
    furos = [(b0, hb, db), (b1, hb, db), a, s]

    def extra(c):
        txt(c, px(-cx.BASE[1] / 2 + 3), py(4), "por trás da travessa do meio, até 36 mm", 8.5, HexColor("#8a6d3b"))
        txt(c, px(-70), py(91) - 3, "esquerda do barco", 9, CINZA)
        txt(c, px(70), py(91) - 3, "direita do barco", 9, CINZA, onde="d")
        ao_meio(c, (b0, b1), 38, (hb, hb))
        ao_meio(c, (s[0],), 43.5, (s[1],))
        for x in (b0, b1):
            nome(c, x, hb - db / 2 - 3.5, "bucim Ø%s" % n(db))
        nome(c, a[0] - a[2] / 2 - 2, a[1], "antena Ø%s" % n(a[2]), "d")
        nome(c, s[0], s[1] + s[2] / 2 + 3, "interruptor Ø%s" % n(s[2]))
    folha(c, "2. Trás da caixa (lado dos jatos)", 2, furos, [
        ["Pousa a caixa numa mesa. Encosta a folha à face de trás, com a borda cortada na mesa e a linha do", "meio ao meio da caixa. Os fechos ficam para a direita. Prende com fita e marca os 4 centros."],
        ["Antes dos furos dos bucins, põe a caixa no barco e passa um lápis pelos 2 furos da travessa do meio.", "Se as marcas não baterem certo com a folha, contam as do lápis."],
        ["Bucins PG7: broca escalonada até 12 e lima redonda até o bucim entrar (Ø%s)." % n(db)],
        ["Antena: Ø%s. Interruptor: Ø%s, ou a medida que vier no teu." % (n(a[2]), n(s[2]))],
        ["Os bucins montam-se ao contrário: a porca de aperto do cabo fica dentro da caixa e só a contraporca fica", "de fora. Entre a caixa e a travessa não cabe mais do que isso."],
    ], extra)


def escreve(destino):
    c = canvas.Canvas(destino, pagesize=A4, invariant=1)
    c.setTitle("SAILSAFE: gabarito de furação da caixa estanque")
    c.setAuthor("SAILSAFE")
    frente(c)
    tras(c)
    c.save()


if __name__ == "__main__":
    pasta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "eletronica_v1", "imprimir")
    escreve(os.path.join(pasta, NOME))
    print("escrito", os.path.join(pasta, NOME))
