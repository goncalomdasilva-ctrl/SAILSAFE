# -*- coding: utf-8 -*-
"""Peças do SAILSAFE para imprimir em 3D (biblioteca de build_eletronica_v1.py).

Tabuleiro da caixa, ponte dos sensores, suporte da antena GPS, aro e suporte da janela da câmara e
base da chave de corte. Cada função devolve a peça como sai da impressora: face lisa em z = 0 e
sem precisar de suportes. O tabuleiro e a ponte usam o X e o Y do barco, por isso é aqui que se
decide onde fica cada coisa dentro da caixa.

PETG, camadas de 0,2 mm, 4 paredes, 40 % de enchimento.
Requer: cadquery
"""
import cadquery as cq

import caixa_ip66 as cx

# ------------------------------------------------ alturas dentro da caixa --
E_TAB = 3.0                                 # espessura do tabuleiro
T_H = cx.PINO_TOPO + E_TAB                  # topo do tabuleiro, a partir do fundo da caixa por fora
PILAR_PI, ESPACADOR = 25.0, 20.0            # debaixo do Pi cabe o conversor; o espaçador é de latão, M2,5
PILAR_PLACA = 5.0
E_PONTE = 3.0
PI_H = T_H + PILAR_PI + 1.4                 # topo da placa do Pi
PONTE_H = PI_H + ESPACADOR                  # face de baixo da ponte

# ------------------------------------------- lugares, em X e Y do barco ----
BAT = (271.0, 306.0, -52.5, 52.5)           # bateria de 2200, atravessada à frente
PI = (311.0, -61.5)                         # canto do Raspberry Pi (cartão à proa, USB à popa)
CONV = (341.0, 404.0, -51.5, -21.5)         # conversor de 5 V, por baixo do Pi
PLACA = (319.0, 409.0, -15.8, 54.2)         # placa de ligações, perfurada de 90 x 70
FITAS = (-16.5, 16.5)                       # duas fitas de velcro de 20 mm
FUROS_PI = [(PI[0] + x, PI[1] + y) for x in (3.5, 61.5) for y in (3.5, 52.5)]
FUROS_PLACA = [(335.0, -12.3), (395.5, -12.3), (322.5, 50.7), (395.5, 50.7)]
LORA = (388.0, -39.2)                       # canto da placa de rádio, do lado do USB (à popa)
GPS = (313.0, -37.3)                        # canto da placa do GPS (36 ao comprido, 25 ao través)
BNO = (356.0, -38.4)                        # canto do BNO055
FUROS_LORA = [(LORA[0] - x, LORA[1] - y) for x in (5, 59) for y in (3, 24)]
FUROS_GPS = [(GPS[0] + x, GPS[1] + y) for x in (3, 33) for y in (3, 22)]
FUROS_BNO = [(BNO[0] + x, BNO[1] + y) for x in (2.5, 17.5) for y in (4.5, 24)]
APOIO_LORA, APOIO_GPS, APOIO_BNO, PERNA_GPS = 4.0, 4.0, 6.0, 10.0

# ------------------------------------------------------ janela da câmara ---
LENTE_Y = 50.0                              # altura do centro da lente, a partir do fundo da caixa por fora
ARO = (64.0, 32.5)                          # aro, acrílico e junta
ARO_C = -2.25                               # o aro fica 2,25 mm abaixo da lente, para não tocar na aba
VAO = (36.0, 19.0, -1.0)                    # abertura: largura, altura e meio (em relação à lente)
PARAF = [(-26.0, 8.0), (26.0, 8.0), (-26.0, -12.5), (26.0, -12.5)]
R_ARO, R_VAO = 6.0, 5.0
E_JUNTA, E_ACR, E_ARO = 1.5, 3.0, 4.0
LENTE_H, FOLGA_LENTE = 8.3, 1.0             # frente da lente à placa; lente ao acrílico
FUROS_CAM = [(-10.5, -.1), (10.5, -.1), (-10.5, 12.4), (10.5, 12.4)]
CHAVE_FURO = (11.0, 21.7)                   # para a XT90-S de 21 x 10,5 mm, medida a 26.12


def cil(x, y, z0, z1, d):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def cone(x, y, z0, z1, d0, d1):
    return cq.Workplane(cq.Solid.makeCone(d0 / 2, d1 / 2, z1 - z0, cq.Vector(x, y, z0)))


def placa(x0, x1, y0, y1, z0, z1, r=0):
    s = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    return s.edges("|Z").fillet(r) if r else s


def rasgo(x, y, comp, larg, ang=0, z0=-1, z1=60):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).slot2D(comp, larg, ang).extrude(z1 - z0)


def canto(x, y, ix, iy, lx, ly, h, e=1.8, z=E_TAB):
    """esquadro que segura o canto de uma peça; ix e iy apontam para dentro da peça"""
    a = placa(*sorted((x - ix * e, x + ix * lx)), *sorted((y - iy * e, y)), z, z + h)
    return a.union(placa(*sorted((x - ix * e, x)), *sorted((y - iy * e, y + iy * ly)), z, z + h))


def tabuleiro():
    """segura tudo o que vai na caixa. Aparafusa em 6 dos 12 pinos com furo; o fundo não se fura."""
    x0, x1, y1 = cx.XM - 87, cx.XM + 87, 61.0
    contorno = placa(x0, x1, -y1, y1, 0, 60, 9)
    s = placa(x0, x1, -y1, y1, 0, E_TAB, 9)
    for x, y in FUROS_PI:
        s = s.union(cil(x, y, 0, E_TAB + PILAR_PI, 7.5)).union(cone(x, y, E_TAB - .01, E_TAB + 6, 9.4, 7.5))
    for x, y in FUROS_PLACA:
        s = s.union(cil(x, y, 0, E_TAB + PILAR_PLACA, 7))
    a, b, c, d = BAT[0] - .3, BAT[1] + .3, BAT[2] - .5, BAT[3] + .5
    for q in ((a, c, 1, 1, 8, 12), (b, c, -1, 1, 8, 12), (a, d, 1, -1, 6, 12), (b, d, -1, -1, 4, 12)):
        s = s.union(canto(*q, 8))
    a, b, c, d = CONV[0] - .3, CONV[1] + .3, CONV[2] - .3, CONV[3] + .3
    for q in ((a, c, 1, 1, 9, 6), (b, c, -1, 1, 9, 6), (a, d, 1, -1, 9, 6), (b, d, -1, -1, 9, 6)):
        s = s.union(canto(*q, 7))
    s = s.intersect(contorno)
    # ---- furos
    for x, y in FUROS_PI:
        s = s.cut(cil(x, y, E_TAB + PILAR_PI - 14, 60, 2.1))                   # rosca M2,5 feita pelo próprio parafuso
    for x, y in FUROS_PLACA:
        s = s.cut(cil(x, y, -1, 60, 2.6))                                      # idem, M3
    for x, y in cx.PINOS[:6]:                                                  # frente e trás; folga de 1,2 mm para cada lado
        s = s.cut(rasgo(cx.XM + x, y, 7, 4.6))
        s = s.cut(cq.Workplane("XY").workplane(offset=.7).center(cx.XM + x, y).slot2D(7, 4.6).workplane(offset=2.4).slot2D(11.8, 9.4).loft(ruled=True))
    for y in FITAS:                                                            # velcro da bateria: passa num rego, por baixo
        s = s.cut(placa(x0 - 5, BAT[1] + 2.6, y - 10.5, y + 10.5, -1, 1.5))
        s = s.cut(placa(x0 - 5, BAT[0] + .2, y - 10.5, y + 10.5, -1, 20)).cut(placa(BAT[1] - .1, BAT[1] + 2.6, y - 10.5, y + 10.5, -1, 20))
    for s1 in (-1, 1):                                                         # entram aqui os corpos dos bucins
        s = s.cut(placa(421.5, 460, *sorted((s1 * 6, s1 * 27)), -1, 20, 2.5))
    for x in (360.0, 390.0):                                                   # abraçadeiras do conversor
        s = s.cut(rasgo(x, CONV[2] - 3.2, 5.5, 2.4)).cut(rasgo(x, CONV[3] + 2.6, 5.5, 2.4))
    for x in (352.0, 384.0):                                                   # abraçadeiras da XT60 e do fusível
        s = s.cut(rasgo(x, 51.8, 5.5, 2.4)).cut(placa(x - 2.75, x + 2.75, y1 - 1.4, y1 + 5, -1, 20))
    s = s.cut(placa(346, 386, 0, 38, -1, 20, 6)).cut(placa(349, 396, -44, -29, -1, 20, 5))       # aliviam e arejam
    return s


def ponte():
    """fica por cima do Pi, em 4 espaçadores: rádio, GPS e rumo longe da potência"""
    x0, x1, y0 = 310.5, 389.0, -66.0
    s = placa(x0, x1, y0, -12.4, 0, E_PONTE, 3).union(placa(353, 378.5, -30, -10.6, 0, E_PONTE, 3))
    for x, y in FUROS_PI:
        s = s.union(cil(x, y, 0, E_PONTE, 9.5)).union(placa(x - 4, x + 4, *sorted((y, -30)), 0, E_PONTE))
    for furos, h, d in ((FUROS_LORA, APOIO_LORA, 5.4), (FUROS_GPS, APOIO_GPS, 6.4), (FUROS_BNO, APOIO_BNO, 5.0)):
        for x, y in furos:
            s = s.union(cil(x, y, 0, E_PONTE + h, d))
    for x, y in FUROS_PI:
        s = s.cut(cil(x, y, -1, 9, 2.8))
    for furos, d in ((FUROS_LORA, 1.7), (FUROS_GPS, 2.6), (FUROS_BNO, 1.7)):
        for x, y in furos:
            s = s.cut(cil(x, y, -1, 20, d))
    return s.cut(placa(336, 376, -59, -46, -1, 9, 5)).cut(placa(320, 342, -31, -19, -1, 9, 4))


def suporte_antena_gps():
    """mesa com 4 pernas por cima da placa do GPS; imprime-se de pernas para o ar. X e Y do barco."""
    cy = GPS[1] + 12.5
    s = placa(GPS[0] - .5, GPS[0] + 37.5, cy - 14.7, cy + 14.7, 0, 2.4, 2.5)
    for x, y in FUROS_GPS:
        s = s.union(cil(x, y, 0, 2.4 + PERNA_GPS, 6.4))
    for x, y in FUROS_GPS:
        s = s.cut(cil(x, y, -1, 20, 3.3))
    s = s.cut(placa(GPS[0] - 5, GPS[0] + 6.5, cy - 6, cy + 6, -1, 9, 1.5))     # por aqui saem os 4 fios e entra o cabo da antena
    return s.cut(placa(GPS[0] + 29, GPS[0] + 36, cy - 6.8, cy, 2.4, 20))       # folga para a ficha dourada


def chapa(z0, esp, d_par):
    """contorno comum ao aro, ao acrílico, à junta e ao suporte; x ao través, y para cima, z para fora"""
    s = cq.Workplane("XY").workplane(offset=z0).center(0, ARO_C).rect(*ARO).extrude(esp).edges("|Z").fillet(R_ARO)
    return s.cut(cq.Workplane("XY").workplane(offset=z0 - 1).pushPoints(PARAF).circle(d_par / 2).extrude(esp + 2))


def vao(z0, esp):
    return cq.Workplane("XY").workplane(offset=z0 - 1).center(0, VAO[2]).rect(*VAO[:2]).extrude(esp + 2).edges("|Z").fillet(R_VAO)


def aro():
    """por fora da caixa: aperta o acrílico e a junta contra a parede"""
    s = chapa(0, E_ARO, 3.3).cut(vao(0, E_ARO))
    return s.edges(cq.selectors.BoxSelector((-VAO[0] / 2 - .1, VAO[2] - VAO[1] / 2 - .1, E_ARO - .1),
                                            (VAO[0] / 2 + .1, VAO[2] + VAO[1] / 2 + .1, E_ARO + .1), boundingbox=True)).chamfer(2)


def suporte_camara(parede=cx.PAREDE):
    """por dentro da caixa. z = 0 é a face que encosta à parede; a câmara aparafusa na outra.
    A espessura depende da parede: a lente tem de ficar a 1 mm do acrílico."""
    e = E_JUNTA_LENTE - parede
    s = cq.Workplane("XY").center(0, ARO_C).rect(*ARO).extrude(e).edges("|Z").fillet(R_ARO)
    s = s.cut(cq.Workplane("XY").pushPoints(PARAF).circle(1.65).extrude(e))
    s = s.cut(cq.Workplane("XY").workplane(offset=e - 2).pushPoints(PARAF).polygon(6, 6.5).extrude(3))      # porcas M3
    s = s.cut(cq.Workplane("XY").rect(13.5, 18).extrude(e).edges("|Z").fillet(2))
    for x, y in FUROS_CAM:
        s = s.cut(cil(x, y, -1, 20, 2.3)).cut(cone(x, y, -.01, 1.25, 4.6, 2.2))                              # cabeça do M2 metida para dentro
    return s


E_JUNTA_LENTE = LENTE_H + FOLGA_LENTE - E_JUNTA            # parede + suporte


def base_chave():
    """tapa o rasgo do convés e segura a tomada da chave de corte; origem no centro do rasgo"""
    w, h = CHAVE_FURO
    s = (placa(-13, 13, -22, 22, 0, 3, 4).union(placa(-8.3, 8.3, -13.6, 13.6, 3, 10, 2))
         .cut(placa(-w / 2, w / 2, -h / 2, h / 2, -1, 20)))
    return s.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(0, -18), (0, 18)]).circle(1.6).extrude(20))


# ficheiro: (função, quantidade, título, para que serve)
IMPRIMIR = {
    "tabuleiro": (tabuleiro, 1, "Tabuleiro da caixa", "Segura bateria, conversor, Raspberry Pi e placa de ligações."),
    "ponte_dos_sensores": (ponte, 1, "Ponte dos sensores", "Rádio, GPS e BNO055 (rumo), por cima do Raspberry Pi."),
    "suporte_antena_gps": (suporte_antena_gps, 1, "Suporte da antena GPS", "Mesa de 4 pernas, por cima da placa do GPS."),
    "janela_aro_exterior": (aro, 1, "Aro da janela", "Por fora da caixa: aperta o acrílico contra a junta."),
    "janela_suporte_camara": (suporte_camara, 1, "Suporte da câmara", "Por dentro da caixa. Para parede de 4 mm."),
    "chave_corte_base": (base_chave, 2, "Base da chave de corte", "Uma em cada casco, no rasgo do convés."),
}
