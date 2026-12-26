# -*- coding: utf-8 -*-
"""Caixa estanque IP66 do SAILSAFE, com as medidas da caixa real.

Medidas tiradas de fotografias com régua (26.12.2026) e dadas pelo Gonçalo (parede de 4 mm e
pinos de 8 mm). Erro esperado: 2 a 3 mm no total. As posições dos pinos vieram de uma fotografia
endireitada pela grelha branca de 19 x 27 quadrados que está no fundo: erro abaixo de 1 mm.

As paredes abrem para cima, há uma aba a toda a volta e a tampa abre para bombordo.
Coordenadas do barco (mm): X proa->popa, Y bombordo(-)/estibordo(+), Z para cima.
Requer: cadquery
"""
import cadquery as cq

XM, Z0 = 353.75, 150.0              # meio da caixa, a meio caminho entre a T1 e a T2; fundo por fora
BASE = (189.0, 139.0)               # por fora, em baixo
ABRE = (.06, .075)                  # quanto cada parede sai por mm de altura (3,4 e 4,3 graus)
PAREDE = 4.0
ABA = (200.0, 156.0)                # rebordo onde a tampa fecha
ABA_H = (65.0, 75.0)                # altura do rebordo, a partir do fundo
TAMPA_H, ALTURA = 83.0, 100.0       # onde acaba o rebordo da tampa; altura total
PINO_H = 8.0                        # os pinos do fundo; o tabuleiro assenta neles
PINO_TOPO = PAREDE + PINO_H

# Furos: (ao través, altura a partir do fundo por fora, diâmetro). O modelo 3D e o gabarito leem daqui.
D_LENTE = 20.0                      # na frente, ao meio; altura em pecas_impressas.LENTE_Y
BUCINS = ((-16.5, 24.0, 12.7), (16.5, 24.0, 12.7))          # PG7; em frente aos 2 furos da TR4
ANTENA = (0.0, 52.0, 6.5)
INTERRUPTOR = (36.0, 50.0, 12.2)

# do meio da caixa: (ao comprido, ao través). Os 12 primeiros têm furo para parafuso.
PINOS = [(s * 71, t * 33) for s in (-1, 1) for t in (-1, 1)] + [(-75.5, 0), (75.5, 0), (0, -52), (0, 52)] \
    + [(s * 37.5, t * 52) for s in (-1, 1) for t in (-1, 1)]
MACICOS = [(s * 83.5, t * 59) for s in (-1, 1) for t in (-1, 1)] + [(-82, 19.5), (82, 19.5)]


def meia(h, dentro=False):
    """meio comprimento e meia largura à altura h"""
    e = PAREDE if dentro else 0
    return BASE[0] / 2 + ABRE[0] * h - e, BASE[1] / 2 + ABRE[1] * h - e


def tronco(a, b, h0, h1, r):
    """sólido entre dois retângulos arredondados, a (em baixo) e b (em cima)"""
    s = [cq.Sketch().rect(*t).vertices().fillet(r).moved(cq.Location(cq.Vector(0, 0, h))) for t, h in ((a, h0), (b, h1))]
    return cq.Workplane("XY").placeSketch(*s).loft(ruled=True)


def dobro(m):
    return 2 * m[0], 2 * m[1]


def bloco(x0, x1, y0, y1, h0, h1, r=0, eixo="|Z"):
    s = cq.Workplane("XY").box(x1 - x0, y1 - y0, h1 - h0, centered=False).translate((x0, y0, h0))
    return s.edges(eixo).fillet(r) if r else s


def poe(s):
    return s.translate((XM, 0, Z0))


def parede(face, y, h):
    """plano encostado por fora à face da frente ("proa") ou de trás ("popa"), a apontar para fora"""
    s = -1 if face == "proa" else 1
    return cq.Plane(origin=(XM + s * meia(h)[0], y, Z0 + h), xDir=(0, s, 0), normal=(s, 0, -ABRE[0]))


def cavidade():
    """todo o espaço livre por dentro, com a tampa fechada (sem descontar os pinos)"""
    baixo = tronco(dobro(meia(PAREDE, True)), dobro(meia(ABA_H[1], True)), PAREDE, ABA_H[1] + .01, 4)
    a, b = dobro(meia(ABA_H[1], True))
    return poe(baixo.union(tronco((a - 4, b - 4), (a - 7, b - 7), ABA_H[1], ALTURA - PAREDE, 4)))


def corpo():
    """a caixa sem tampa e sem furos"""
    fora = tronco(BASE, dobro(meia(ABA_H[0] + 1)), 0, ABA_H[0] + 1, 6).faces("<Z").edges().fillet(2)
    aba = bloco(-ABA[0] / 2, ABA[0] / 2, -ABA[1] / 2, ABA[1] / 2, ABA_H[0], ABA_H[1] - 3, 8)
    a, b = dobro(meia(ABA_H[1], True))
    # por dentro da aba há uma parede mais alta, com um rego, onde encosta a borracha da tampa
    rebordo = tronco((a + 9, b + 9), (a + 9, b + 9), ABA_H[1] - 4, ABA_H[1], 7)
    rego = tronco((a + 5.6, b + 5.6), (a + 5.6, b + 5.6), ABA_H[1] - 2, ABA_H[1] + 1, 6).cut(tronco((a + 2.6, b + 2.6), (a + 2.6, b + 2.6), ABA_H[1] - 3, ABA_H[1] + 2, 5))
    dentro = tronco(dobro(meia(PAREDE, True)), dobro(meia(ABA_H[1] + 1, True)), PAREDE, ABA_H[1] + 1, 4)
    s = fora.union(aba).union(rebordo).cut(rego).cut(dentro)
    pinos = (cq.Workplane("XY").workplane(offset=PAREDE - .5).pushPoints(PINOS).circle(3.75).circle(1.75).extrude(PINO_H + .5)
             .union(cq.Workplane("XY").workplane(offset=PAREDE - .5).pushPoints(MACICOS).circle(4.7).extrude(PINO_H + .5)))
    s = s.union(pinos)
    for x in (-58.5, 58.5):
        s = s.union(bloco(x - 18.5, x + 18.5, ABA[1] / 2 - 1, ABA[1] / 2 + 2, 61, 72, 1))           # onde os fechos agarram
        for k in (-1, 1):
            s = s.union(bloco(x + 14.5 * k - 4, x + 14.5 * k + 4, -ABA[1] / 2 - 6, -ABA[1] / 2 + 1, 66, 75, 1.5))      # dobradiças
    olhal = cq.Workplane("XY").workplane(offset=67).center(0, ABA[1] / 2 + 1.5).circle(6).extrude(5)
    s = s.union(olhal).cut(cq.Workplane("XY").workplane(offset=60).center(0, ABA[1] / 2 + 3).circle(2.4).extrude(20))
    return poe(s)


def tampa():
    a, b = ABA
    s = bloco(-a / 2, a / 2, -b / 2, b / 2, ABA_H[1] + .4, TAMPA_H, 8)
    s = s.union(tronco((a - 3, b - 3), (a - 9, b - 9), TAMPA_H - 1, ALTURA, 8).faces(">Z").edges().fillet(4))
    s = s.cut(tronco((a - 11, b - 11), (a - 17, b - 17), ABA_H[1] - 1, ALTURA - PAREDE, 5))
    for x in (-58.5, 58.5):
        s = s.union(bloco(x - 9.5, x + 9.5, -b / 2 - 6, -b / 2 + 1, 72.4, 80, 1.5))
    return poe(s)


def junta():
    """borracha cinzenta, colada à tampa"""
    c, d = dobro(meia(ABA_H[1], True))
    return poe(tronco((c + 7, d + 7), (c + 7, d + 7), ABA_H[1] - 1.6, ABA_H[1] + .6, 6).cut(
        tronco((c + 1.6, d + 1.6), (c + 1.6, d + 1.6), ABA_H[1] - 3, ABA_H[1] + 3, 5)))


def fechos():
    """os dois manípulos, a estibordo: rodam no rebordo da tampa e agarram por baixo da aba"""
    y = ABA[1] / 2
    s = None
    for x in (-58.5, 58.5):
        f = (cq.Workplane("YZ").workplane(offset=x - 17).polyline([(y + 2.4, 87), (y + 8, 85), (y + 9.6, 70), (y + 8.6, 52), (y + 12, 37), (y + 9.6, 36.4),
                                                                   (y + 5, 52), (y + 2.4, 61)]).close().extrude(34).edges("|X").fillet(.9))
        s = f if s is None else s.union(f)
    return poe(s)
