#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - eletrónica v1: caixa IP66, cascos e toda a cablagem (gerado, não editar à mão).

Dentro da caixa: bateria de 2200, conversor de 5 V, Raspberry Pi, ESP32 dos motores, placa de
rádio, sensores e a janela da câmara. Em cada casco: bateria do motor, fusível, chave de corte,
relé, módulo do relé, ESC e motor. Cada fio começa e acaba num terminal, e tools/confere_eletronica.py
confirma-o, com os choques e os raios de curvatura.

Sistema de coordenadas igual ao build_madeira_v8.py (mm): X proa->popa, Y bombordo(-)/estibordo(+),
Z quilha->cima. Convés a z = 146. O casco desenha-se a estibordo e espelha-se para bombordo.

SÃO PROPOSTAS, para o Gonçalo aprovar (não mudam nenhuma ligação elétrica): o tabuleiro que
prende tudo dentro da caixa, a placa de ligações, o painel do motor, o sítio do interruptor e a
base da chave de corte. O percurso dos tubos de água também está por confirmar.

Uso:  python3 build_eletronica_v1.py [pasta_de_saida]
Requer: cadquery (pip install cadquery)
"""
import csv
import math
import os
import sys
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pecas_eletronica import (CABOS, COMPS, COR, XT60, XT90, Cabo, Comp, ads1015, bno055, borne, conversor_5v,  # noqa: E402
                              dupont, esc_40a, esp32_devkit, espacadores, ficha_micro, ficha_usb_a, ficha_xt, forma_cq,
                              fusivel_linha, gps_neo8m, lipo, lora32, modulo_mosfet, paralelo, parafuso, raspberry_pi_4,
                              rele_80a, resistencia)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "eletronica_v1")

# ----------------------------------------------------------- parâmetros ----
# Caixa IP66 (cotas exteriores do v8). POR MEDIR na caixa real: PAREDE e
# Z_JUNTA (altura a que a tampa fecha). A janela tem de caber toda abaixo dela.
# Desde a madeira R7 os calços C1 têm 4 mm, por isso a caixa assenta a z = 150.
CX0, CX1, CY, CZ0, CZ1 = 252.0, 456.0, 77.5, 150.0, 250.0
PAREDE = 2.5
Z_JUNTA = CZ0 + 80

# Janela
ZL = CZ0 + 57                    # centro da lente, a 57 mm do fundo (gabarito)
LARG, ALT, R = 60.0, 40.0, 6.0   # aro, acrílico, junta e suporte
VAO_L, VAO_A = 36.0, 22.0        # vão do aro
PAR_Y, PAR_Z = 25.0, 15.0        # 4 parafusos M3 x 20
E_JUNTA, E_ACR, E_ARO, E_SUP = 1.5, 3.0, 4.0, 3.0
D_FURO = 20.0                    # furo da lente na caixa
LENTE_H = 8.3                    # frente da lente à placa (aprox., confirmar)
FOLGA_LENTE = 1.0                # lente ao acrílico
AJUSTE = 2.0                     # curso das ranhuras, para cima e para baixo

# Antena LoRa (passagem SMA de painel no costado de estibordo)
ANT_X, ANT_Z, D_SMA = 444.0, CZ0 + 63, 6.5

# Bucins PG9 na face de ré, alinhados com os 3 furos da TR4 (madeira R8)
BUC_Y, BUC_Z, D_BUC = (-30.0, 0.0, 30.0), CZ0 + 16, 15.5
E_ORING, ROSCA = 1.5, 6.5        # O-ring e comprimento de rosca (confirmar no bucim)

# PROPOSTA: interruptor estanque da eletrónica na face de ré, por cima da travessa do meio.
# Ainda não está no gabarito de furação.
INT_Y, INT_Z, D_INT = 34.0, CZ0 + 65, 12.2

# PROPOSTA: base impressa da chave de corte, no rasgo D do convés (centro do rasgo).
# Feita para uma XT90-S de 21,2 x 10,5 mm: MEDIR a ficha antes de imprimir.
CHAVE_X, CHAVE_Y = 526.0, 145.0
CHAVE_FURO = (11.0, 21.7)

# Secções e diâmetros por fora dos fios
S6, D6 = "12 AWG (3,3 mm²) ou mais grosso", 4.5
S15, D15 = "1,5 mm²", 3.0
S075, D075 = "0,75 mm²", 2.2
S022, D022 = "0,22 mm²", 1.3


def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))


# Plano da janela: origem no centro da lente, na face exterior da caixa.
# x local = Y do barco, y local = Z do barco, normal = para vante (-X).
def plano(u=0.0):
    """u = distância à face da caixa, positiva para fora"""
    return cq.Workplane(cq.Plane(origin=(CX0 - u, 0, ZL), xDir=(0, -1, 0), normal=(-1, 0, 0)))


CANTOS = [(i * PAR_Y, j * PAR_Z) for i in (-1, 1) for j in (-1, 1)]


def chapa(u0, esp, d_par):
    return (plano(u0).rect(LARG, ALT).extrude(esp).edges("|X").fillet(R)
            .cut(plano(u0 - 1).pushPoints(CANTOS).circle(d_par / 2).extrude(esp + 2)))


def janela(u0, esp, larg, alt, r):
    return plano(u0 - 1).rect(larg, alt).extrude(esp + 2).edges("|X").fillet(r)


# ------------------------------------------------------------ caixa IP66 --
ext = box(CX0, -CY, CZ0, CX1 - CX0, 2 * CY, CZ1 - CZ0).edges("|Z").fillet(5)
inte = box(CX0 + PAREDE, -CY + PAREDE, CZ0 + PAREDE, CX1 - CX0 - 2 * PAREDE, 2 * (CY - PAREDE), CZ1 - CZ0 - 2 * PAREDE).edges("|Z").fillet(3)
casca = ext.cut(inte)
casca = casca.cut(plano(-PAREDE - 1).circle(D_FURO / 2).extrude(PAREDE + 2))
casca = casca.cut(plano(-PAREDE - 1).pushPoints(CANTOS).circle(1.6).extrude(PAREDE + 2))
sma = cq.Workplane(cq.Plane(origin=(ANT_X, CY - PAREDE - 1, ANT_Z), xDir=(1, 0, 0), normal=(0, 1, 0)))
casca = casca.cut(sma.circle(D_SMA / 2).extrude(PAREDE + 2))
tras = cq.Workplane(cq.Plane(origin=(CX1 - PAREDE - 1, 0, BUC_Z), xDir=(0, 1, 0), normal=(1, 0, 0)))
casca = casca.cut(tras.pushPoints([(y, 0) for y in BUC_Y]).circle(D_BUC / 2).extrude(PAREDE + 2))
casca = casca.cut(tras.pushPoints([(INT_Y, INT_Z - BUC_Z)]).circle(D_INT / 2).extrude(PAREDE + 2))
corte = box(0, -200, Z_JUNTA, 900, 400, 200)
Comp("caixa_IP66_corpo", "Caixa estanque IP66").solido("caixa", casca.cut(corte), "caixa")
Comp("caixa_IP66_tampa", "Tampa da caixa estanque", "Altura da junta por medir na caixa real.").solido("tampa", casca.intersect(corte), "caixa")

# ---------------------------------------------------------------- janela --
junta = chapa(0, E_JUNTA, 3.3).cut(janela(0, E_JUNTA, VAO_L, VAO_A, 5))
acr = chapa(E_JUNTA, E_ACR, 3.5)
u_aro = E_JUNTA + E_ACR
aro = chapa(u_aro, E_ARO, 3.3).cut(janela(u_aro, E_ARO, VAO_L, VAO_A, 5))
aro = aro.edges(cq.selectors.BoxSelector((CX0 - u_aro - E_ARO - .1, -VAO_L / 2 - .1, ZL - VAO_A / 2 - .1),
                                         (CX0 - u_aro - E_ARO + .1, VAO_L / 2 + .1, ZL + VAO_A / 2 + .1),
                                         boundingbox=True)).chamfer(2.0)

u_placa = E_JUNTA - FOLGA_LENTE - LENTE_H          # face da frente da placa da câmara
u_sup = -PAREDE - E_SUP                            # face interior do suporte
poste = u_sup - u_placa
FUROS_CAM = [(-10.5, -0.1), (10.5, -0.1), (-10.5, 12.4), (10.5, 12.4)]


def ranhuras(u0, h, larg):
    return plano(u0).pushPoints(FUROS_CAM).slot2D(larg + 2 * AJUSTE, larg, 90).extrude(h)


sup = chapa(u_sup, E_SUP, 3.3).cut(plano(u_sup - 1).rect(13.5, 18).extrude(E_SUP + 2).edges("|X").fillet(2))
sup = sup.union(ranhuras(u_placa, poste + 0.3, 5.4))
sup = sup.cut(ranhuras(u_placa - 1, 20, 2.3))
sup = sup.cut(ranhuras(-PAREDE - 2.0, 3, 4.3))     # porcas M2 embutidas: a parede encosta aqui

u_cab = u_aro + E_ARO
anil = plano(u_cab).pushPoints(CANTOS).circle(4.5).circle(1.6).extrude(1.2)
par = (plano(u_cab + 1.2).pushPoints(CANTOS).circle(2.85).extrude(1.9)
       .union(plano(u_cab + 1.2 - 20).pushPoints(CANTOS).circle(1.5).extrude(20.5))
       .union(plano(u_sup - 2.4).pushPoints(CANTOS).polygon(6, 6.35).extrude(2.4)))
c = Comp("janela", "Janela da câmara", "Aro e suporte impressos, acrílico de 3 mm e junta de borracha.")
c.solido("junta EPDM", junta, "borracha").solido("acrílico", acr, "acrilico").solido("aro", aro, "laranja")
c.solido("suporte da câmara", sup, "laranja").solido("anilhas vedantes", anil, "borracha").solido("parafusos M3 x 20", par, "metal")

# Camera Module 3: placa 25 x 23,862, furos a 2 mm dos bordos
cam = (plano(u_placa - 1.1).center(0, 14.4 - 23.862 / 2).rect(25, 23.862).extrude(1.1)
       .cut(plano(u_placa - 2).pushPoints(FUROS_CAM).circle(1.1).extrude(4)))
XB = CX0 - (u_placa - 1.1)                         # face de trás da placa da câmara
c = Comp("camara", "Câmara (Camera Module 3 Wide)", "Grava a bordo; não entra no controlo do barco.")
c.solido("placa", cam, "pcb_verde")
c.solido("lente", plano(u_placa).rect(10.8, 10.8).extrude(5.8).union(plano(u_placa + 5).circle(3.475).extrude(LENTE_H - 5)), "preto")
c.caixa("ligador da fita", XB, XB + 2.7, -10, 10, ZL - 9.15, ZL - 3.65, "preto", r=.2)
c.porta("fita", (XB + 1.3, 0, ZL - 9))

# ------------------------------------------------- o que segura tudo ------
# PROPOSTA: tabuleiro de 3 mm, com tudo aparafusado e uma aba para a placa de rádio. O fundo da
# caixa não se fura; assim monta-se e testa-se tudo na bancada e entra na caixa de uma vez.
T = CZ0 + PAREDE + 3                               # topo do tabuleiro
c = Comp("tabuleiro", "Tabuleiro da eletrónica (proposta)", "Chapa de 3 mm com tudo aparafusado: monta-se fora da caixa e o fundo não se fura.")
c.caixa("chapa", 257, 428, -73, 73, T - 3, T, "tabuleiro", r=.8)
for x0, x1, z0, z1 in ((331, 405, CZ0 + 41, CZ0 + 74), (331, 340, T, CZ0 + 41), (396, 405, T, CZ0 + 41)):
    c.caixa("suporte do rádio", x0, x1, 70, 73, z0, z1, "tabuleiro", r=.8)

# ------------------------------------------------- energia da eletrónica ---
BAT = Comp("bateria_eletronica_3S_2200", "Bateria da eletrónica, LiPo 3S 2200 mAh", "Só alimenta a caixa. Nunca se liga às baterias dos motores.",
           o=(257.5, 52.5, T), x=(0, -1, 0))
lipo(BAT, 105, 35, 25, "LiPo 3S 2200 mAh\n11,1 V · eletrónica", "f0b323")
for y0, y1, z0, z1 in ((-1.3, 36.3, 25, 26.2), (-1.3, -.1, 0, 25), (35.1, 36.3, 0, 25)):
    BAT.caixa("fita de velcro", 62, 78, y0, y1, z0, z1, "vermelho", r=.3)
BAT.porta("+", (0, 20.5, 8.5)).porta("-", (0, 27.5, 16.5))

F60 = Comp("ficha_XT60_eletronica", "Fichas XT60 da bateria de 2200", "É aqui que se desliga a bateria para carregar.", o=(355, 64, T + 8.5), z=(0, 1, 0))
ficha_xt(F60, XT60)

FUS = Comp("fusivel_eletronica", "Fusível de 10 A da eletrónica", "Em linha, no positivo da bateria de 2200.", o=(389, 64, T))
fusivel_linha(FUS, 10, "vermelho")

INT = Comp("interruptor_eletronica", "Interruptor estanque (sítio proposto)", "Liga e desliga a eletrónica por fora, com a caixa fechada. Falta juntar ao gabarito de furação.",
           o=(CX1, INT_Y, INT_Z))
INT.caixa("corpo", -28, -PAREDE - .2, -6.5, 6.5, -7, 7, "preto", r=1)
INT.cil("rosca", (-PAREDE - .2, 0, 0), "x", 12, PAREDE + 2.6, "metal").cil("porca", (0, 0, 0), "x", 16, 2.4, "metal")
INT.cil("capa de borracha", (2.4, 0, 0), "x", 14, 4, "borracha", d2=9).cil("alavanca", (6, 0, 0), (1, 0, .32), 6.4, 9, "borracha", d2=5)
for y, n in ((4, "1"), (-4, "2")):
    INT.caixa("terminais", -35, -28, y - 2.4, y + 2.4, -.4, .4, "metal", r=0)
    INT.porta(n, (-32, y, -.3))

DC = Comp("conversor_5V", "Conversor DC-DC de 5 V", "Recebe a bateria de 2200 e dá 5,1 V ao Raspberry Pi.", o=(333, -4, T + 5.6), x=(0, 1, 0))
conversor_5v(DC)
espacadores(DC, ((4, 4), (61, 4), (4, 31), (61, 31)), -5.6, -1.6)

# -------------------------------------------------------- Raspberry Pi 4 ---
ZP = T + 6.9                                       # topo da placa do Pi
PI = Comp("raspberry_pi_4", "Raspberry Pi 4", "Navegação, GPS, rumo e registo. Alimentado pelos pinos 2, 4 (+5 V), 6 e 14 (GND).", o=(300, -72, ZP))
raspberry_pi_4(PI)
espacadores(PI, ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)), -6.9, -1.4)
FICHAS_PI = Comp("fichas_GPIO", "Fichas nos pinos do Raspberry Pi", "Pinos 1, 3, 5 e 9 para os sensores; 8, 10, 17 e 20 para o GPS.", o=(300, -72, ZP))
for n in (1, 3, 5, 9, 8, 10, 17, 20):
    x, y, _ = PI.pino(n)
    dupont(FICHAS_PI, "p%d" % n, x, y, 2.6)
SOLDA_PI = Comp("alimentacao_do_Pi", "Entrada de 5 V no Raspberry Pi", "Fios soldados aos pinos, com manga. Nunca ligar o USB-C ao mesmo tempo.", o=(300, -72, ZP))
for n, cor in ((2, "vermelho"), (4, "vermelho"), (6, "preto"), (14, "preto")):
    x, y, _ = PI.pino(n)
    SOLDA_PI.cil("p%d" % n, (x, y, 2.6), "z", 2.5, 6.6, cor)
    SOLDA_PI.porta("p%d" % n, (x, y, 8.5))

CAP = Comp("condensador_5V", "Condensador de 1000 µF", "Reservatório para os picos de corrente do Pi, soldado aos pinos 4 e 6.", o=(315, -10.3, T + 5.2))
CAP.cil("corpo", (0, 0, 0), "x", 10, 18, "condensador").cil("corpo", (18, 0, 0), "x", 9.2, .25, "metal", fino=True)
CAP.caixa("corpo", 2, 17.9, -5.06, -4.9, -1.4, 1.4, "cinza_claro", r=0, fino=True)
CAP.porta("+", (.3, -1.6, 0)).porta("-", (.3, 1.6, 0))

# ---------------------------------------------------- placa de ligações ---
# PROPOSTA: placa perfurada de 70 x 90 com o que hoje andaria no ar: ESP32 em suportes, um bloco
# de 6 bornes por casco, o ADC, os três divisores de tensão e a entrada da placa de rádio.
ZB = T + 9.1                                       # topo da placa
PL = Comp("placa_de_ligacoes", "Placa de ligações 70 × 90 (proposta)", "Junta num só sítio o ESP32, os bornes dos dois cascos, o ADC e as resistências. As ligações entre eles são soldadas por baixo.")
PL.caixa("placa perfurada", 334, 424, -14, 56, ZB - 1.6, ZB, "perfurada", r=.3)
espacadores(PL, ((337, -11), (421, -11), (337, 53), (421, 53)), T, ZB - 1.6, d=4.6)
for x, y in ((421, -11), (421, 53), (337, 53)):
    parafuso(PL, (x, y, ZB))
PL.cil("barra de GND", (384.4, -13, ZB + .5), "y", 1, 52, "metal")

for lado, y0 in (("BB", -3.0), ("EB", 26.0)):
    n = "bornes_%s" % lado
    B = Comp(n, "Bornes do cabo de %s" % ("bombordo" if lado == "BB" else "estibordo"),
             "1 sinal do ESC · 2 GND · 3 corte · 4 GND · 5 tensão · 6 reserva")
    borne(B, "borne", 386, y0, 6, 3.5, ZB, nomes=["1", "2", "3", "4", "5", "6"])

ESP = Comp("esp32_motores", "ESP32 dos motores", "Recebe ordens do Pi por USB e gera o sinal dos dois ESCs. Encaixa em suportes.", o=(352, 0, ZB + 10.1), x=(0, 1, 0))
esp32_devkit(ESP)

ADC = Comp("ads1015", "ADC ADS1015", "Mede as três baterias: A0 bombordo, A1 estibordo, A2 a de 2200.", o=(410.5, 38, ZB + 5.7), x=(0, 1, 0))
ads1015(ADC)

DIV = Comp("divisores_de_tensao", "Resistências e condensadores dos divisores", "2 kΩ para o GND em cada leitura e os 10 kΩ da bateria de 2200; 1 µF para tirar o ruído.")
for y, valor in ((16.5, "2 kΩ"), (21, "2 kΩ"), (25.5, "2 kΩ"), (30, "10 kΩ")):
    resistencia(DIV, "%s" % valor, (376, y, ZB + 1.7), "x", valor, pe=ZB)
for x in (370.5, 376, 381.5):
    DIV.caixa("1 µF", x - 2.3, x + 2.3, 34.7, 37.3, ZB + .8, ZB + 6.4, "ceramica", r=.8)
    for dx in (-1.27, 1.27):
        DIV.cil("1 µF", (x + dx, 36, ZB), "z", .6, 1.2, "metal", fino=True)
DIV.cil("entrada da 2200", (369.6, 51, ZB), "z", 2.6, .9, "metal").porta("bat", (369.6, 51, ZB + .7))

LIG = Comp("ligador_radio", "Entrada da placa de rádio", "Corte de bombordo, corte de estibordo e GND.")
LIG.caixa("ligador", 371.5, 381.5, 42.2, 47.8, ZB, ZB + 9.5, "branco", r=.4)
I2C = Comp("ligador_sensores", "Entrada dos sensores (I²C)", "3,3 V, dados, relógio e GND, do Raspberry Pi para o ADC e o BNO055.")
I2C.caixa("ligador", 337, 342.6, -13.2, -2.8, ZB, ZB + 9.5, "branco", r=.4)

BNO = Comp("bno055", "BNO055 (rumo)", "Alto e longe dos fios de potência, por causa do campo magnético.", o=(400, -13.5, CZ0 + 64.6))
bno055(BNO)
espacadores(BNO, ((2.5, 24), (17.5, 24), (17.5, 4.5)), ZB - CZ0 - 64.6, -1.6, d=4.6)
for x, y in ((2.5, 24), (17.5, 24), (17.5, 4.5)):
    parafuso(BNO, (x, y, 0), d=4.6, h=1.4)

# ------------------------------------------------------------- GPS e rádio --
GPS = Comp("gps_neo8m", "GPS NEO-8M", "O ponto mais alto da caixa, por dentro da tampa.", o=(260, 47, CZ0 + 90))
gps_neo8m(GPS)
GPS.caixa("coluna", 17, 25, 20.4, 26, T - CZ0 - 90, -3.6, "tabuleiro", r=.6)
GPS.caixa("coluna", 0, 25, 0, 26, -3.6, -1.7, "tabuleiro", r=.6)

LORA = Comp("radio_LoRa32_868", "Placa de rádio LoRa 868 MHz", "Recebe as coordenadas e a ordem de corte. É outra placa, não o ESP32 dos motores.",
            o=(400.5, 64.9, CZ0 + 71), x=(-1, 0, 0), z=(0, -1, 0))
lora32(LORA)
espacadores(LORA, ((5, 3), (59, 3), (5, 24), (59, 24)), -5.1, -1.6, d=4.5)
for k, n in ((13, "corte BB"), (14, "corte EB"), (15, "GND")):
    LORA.porta(n, (8 + 2.54 * k, 25.7, 0))

ant = (sma.circle(D_SMA / 2 - .15).extrude(PAREDE + 1 + 12)
       .union(cq.Workplane(cq.Plane(origin=(ANT_X, CY, ANT_Z), xDir=(1, 0, 0), normal=(0, 1, 0))).polygon(6, 9.2).extrude(2.5)))
c = Comp("antena_passagem_SMA", "Passagem da antena no costado")
c.solido("passagem", ant, "ouro").cil("traseira", (ANT_X, CY - PAREDE - 11, ANT_Z), "y", 6.4, 10.2, "ouro")
c.porta("cabo", (ANT_X, CY - PAREDE - 10.5, ANT_Z))
haste = (box(ANT_X - 5, CY + 9, ANT_Z - 6, 10, 11, 12)
         .union(cq.Workplane("XY").circle(6.45).extrude(183).translate((ANT_X, CY + 14.5, ANT_Z + 6))))
Comp("antena_LoRa_868", "Antena LoRa 868 MHz", "Nunca ligar a placa de rádio sem antena.").solido("antena", haste, "preto")

# --------------------------------------------------------------- bucins ----
# Montados ao contrário: corpo e aperto por dentro, só a contraporca por fora,
# porque entre a caixa e a T2 há 6,5 mm. O do meio é reserva e fica tapado.
for y, nome in zip(BUC_Y, ("cabo_BB", "reserva", "cabo_EB")):
    f = cq.Workplane(cq.Plane(origin=(CX1 - PAREDE - E_ORING, y, BUC_Z), xDir=(0, 1, 0), normal=(1, 0, 0)))
    b = (f.polygon(6, 21.9).circle(4.2).extrude(-6)
         .union(f.workplane(offset=-20).circle(9.5).circle(4.2).extrude(14))
         .union(f.circle(7.4).circle(4.2).extrude(ROSCA)))
    c = Comp("bucim_PG9_%s" % nome, "Bucim PG9" + (" de reserva, tapado" if nome == "reserva" else ""),
             "" if nome == "reserva" else "Aperta e veda o cabo no furo da caixa.")
    c.solido("corpo", b, "cinza")
    vedante = f.workplane(offset=-21).circle(4.3)
    c.solido("vedante", vedante.extrude(12) if nome == "reserva" else vedante.circle(2.3).extrude(12), "borracha")
    c.solido("O-ring", f.circle(9.3).circle(7.4).extrude(E_ORING), "borracha")
    c.solido("porca", f.workplane(offset=E_ORING + PAREDE).polygon(6, 21).circle(7.4).extrude(4.5), "cinza")

# ------------------------------------------------- fichas dos cabos USB ----
U_ESP = Comp("usb_esp32", "Ficha USB do ESP32", o=(352, -1.2, ZB + 11.6), x=(0, -1, 0))
ficha_micro(U_ESP)
U_LORA = Comp("usb_radio", "Ficha USB da placa de rádio", o=(401.5, 63.4, CZ0 + 57.5), z=(0, -1, 0))
ficha_micro(U_LORA)
for n, y, t in (("usb_pi_esp32", -45, "ESP32 dos motores"), ("usb_pi_radio", -63, "placa de rádio")):
    ficha_usb_a(Comp(n, "Ficha USB no Pi, da %s" % t if "placa" in t else "Ficha USB no Pi, do %s" % t, o=(387.7, y, ZP + 4.6)))
P_SMA = Comp("rabicho_SMA", "Ficha do cabo da antena", o=(327, 63.5, CZ0 + 57.5), x=(-1, 0, 0))
P_SMA.cil("ficha", (0, 0, 0), "x", 8, 7, "ouro").cil("ficha", (7, 0, 0), "x", 5, 4, "borracha").porta("cabo", (10, 0, 0))


# ================================================================ cabos ===
def P(comp, porta):
    return COMPS[comp].portas[porta]


def fita(nome, pontos, larg, titulo):
    """fita plana: percurso no plano XZ, com `larg` ao longo de y"""
    e = [cq.Edge.makeLine(cq.Vector(*a), cq.Vector(*b)) if len(s) == 2 else cq.Edge.makeThreePointArc(*[cq.Vector(*q) for q in s])
         for s in pontos for a, b in [s[:2]]]
    return cq.Workplane(cq.Plane(origin=pontos[0][0], xDir=(0, 1, 0), normal=(0, 0, 1) if pontos[0][1][2] > pontos[0][0][2] else (0, 0, -1)))\
        .rect(larg, .3).sweep(cq.Workplane(cq.Wire.assembleEdges(e)))


# Fita da câmara: 15 vias, 16 mm, com duas dobras a 45° por cima da bateria
ZF, XC, XPI, YPI = CZ0 + 34.3, XB + 1.3, 346.5, -60.5
FITA = Comp("fita_da_camara", "Fita da câmara (15 vias)", "Vai da câmara à entrada CAMERA do Raspberry Pi. Dobra-se a 45°, sem vincar.")
for x, z, s in ((XC, P("camara", "fita")[2] + 3, 1), (XPI, ZP + 3.2, -1)):
    a = math.sqrt(.5) * 4
    v = fita("", [((x, 0, z), (x, 0, ZF + (4 if s > 0 else -4))),
                  ((x, 0, ZF + (4 if s > 0 else -4)), (x + s * (4 - a), 0, ZF + (4 - a if s > 0 else -4 + a)), (x + s * 4, 0, ZF)),
                  ((x + s * 4, 0, ZF), (x + s * 6, 0, ZF))], 16, "")
    FITA.solido("fita", v.translate((0, 0 if s > 0 else YPI, 0)), "fita")
    zz = (z - 1, z + 6) if s < 0 else (z - 9, z - 2)
    FITA.caixa("ponta", x - .3, x + .3, (0 if s > 0 else YPI) - 8, (0 if s > 0 else YPI) + 8, zz[0], zz[1], "azul", r=0, fino=True)
xa, xb = 272, 288                                 # faixa que atravessa a bateria
FITA.solido("fita", cq.Workplane("XY").workplane(offset=ZF - .15).polyline(
    [(XPI - 6, YPI - 8), (xb, YPI - 8), (xa, YPI + 8), (xa, -8), (XC + 6, -8), (XC + 6, 8), (xa, 8), (xb, -8), (xb, YPI + 8), (XPI - 6, YPI + 8)]
).close().extrude(.3), "fita")

# ---- energia: bateria -> XT60 -> fusível -> interruptor -> conversor -> Pi
a, b = P("bateria_eletronica_3S_2200", "+"), P("ficha_XT60_eletronica", "f+")
Cabo("bat2200_mais", [a, (a[0], 64, a[2]), (312, 64, b[2]), b], D15, "vermelho", 9, "Positivo da bateria de 2200", "bateria de 2200 (+)", "ficha XT60", S15)
a, b = P("bateria_eletronica_3S_2200", "-"), P("ficha_XT60_eletronica", "f-")
Cabo("bat2200_menos", [a, (a[0], 64, a[2]), (312, 64, b[2]), b], D15, "preto", 9, "Negativo da bateria de 2200", "bateria de 2200 (−)", "ficha XT60", S15)
a, b = P("ficha_XT60_eletronica", "m+"), P("fusivel_eletronica", "a")
Cabo("eletronica_mais_1", [a, b], D15, "vermelho", 6, "Positivo da eletrónica", "ficha XT60", "fusível de 10 A", S15)
a, b = P("fusivel_eletronica", "b"), P("interruptor_eletronica", "1")
Cabo("eletronica_mais_2", [a, (438, 64, a[2]), (438, 61, a[2] + 14), (b[0], b[1], b[2] - 26), b], D15, "vermelho", 9,
     "Positivo da eletrónica", "fusível de 10 A", "interruptor", S15)
a, b = P("interruptor_eletronica", "2"), P("conversor_5V", "in+")
Cabo("eletronica_mais_3", [a, (a[0], a[1], a[2] - 23), (403, 60, CZ0 + 34), (b[0], 60, CZ0 + 34), (b[0], b[1], b[2] + 8), b], D15, "vermelho", 9,
     "Positivo da eletrónica", "interruptor", "conversor de 5 V (entrada +)", S15)
a, b = P("ficha_XT60_eletronica", "m-"), P("conversor_5V", "in-")
Cabo("eletronica_menos", [a, (386, 64, a[2]), (386, 64, a[2] + 12), (b[0], 64, a[2] + 12), (b[0], b[1], b[2] + 6), b], D15, "preto", 6,
     "Negativo da eletrónica", "ficha XT60", "conversor de 5 V (entrada −)", S15)
for n, sinal, dx, cor in ((2, "+", -1.3, "vermelho"), (4, "+", 1.3, "vermelho"), (6, "-", -1.3, "preto"), (14, "-", 1.3, "preto")):
    a, b = P("conversor_5V", "out" + sinal), P("alimentacao_do_Pi", "p%d" % n)
    Cabo("5V_pino%d" % n, [(a[0] + dx, a[1], a[2]), (a[0] + dx, a[1], ZP + 14.5), (b[0], -9.5, ZP + 14.5), (b[0], b[1], ZP + 14.5), b], D075, cor, 4.4,
         "Alimentação do Pi, %s" % ("+5 V" if sinal == "+" else "GND"), "conversor de 5 V (saída %s)" % ("+" if sinal == "+" else "−"), "pino %d do Raspberry Pi" % n, S075)
for n, s, cor in ((4, "+", "vermelho"), (6, "-", "preto")):
    a, b = P("condensador_5V", s), P("alimentacao_do_Pi", "p%d" % n)
    Cabo("condensador_pino%d" % n, [a, (b[0] - .2, a[1], a[2]), (b[0], b[1] + 1.3, b[2] - 3.5), (b[0], b[1] + .9, b[2] - 3.3)], 1.1, cor, 2.5,
         "Perna do condensador, com manga", "condensador (%s)" % ("+" if s == "+" else "−"), "pino %d do Raspberry Pi" % n)
a, b = P("conversor_5V", "in+"), P("divisores_de_tensao", "bat")
Cabo("leitura_2200", [(a[0] + 1.6, a[1] - 1.4, a[2]), (a[0] + 1.6, 57.1, a[2] + 14), (b[0], 57.1, a[2] + 14), (b[0], b[1], b[2] + 7), b], D022, "vermelho", 4,
     "Leitura da bateria de 2200", "positivo depois do interruptor", "resistência de 10 kΩ e entrada A2 do ADC", S022)

# ---- sensores, GPS, rádio e USB
nomes_i2c = ((1, "3,3 V", "vermelho"), (3, "dados (SDA)", "azul"), (5, "relógio (SCL)", "amarelo"), (9, "GND", "preto"))
for k, (n, t, cor) in enumerate(nomes_i2c):
    a = P("fichas_GPIO", "p%d" % n)
    d, z, y = (1.5 - k) * 1.5, a[2] + 5.5, -4.2 - 2.54 * k
    Cabo("i2c_%d" % (k + 1), [a, (a[0], a[1], z), (a[0], -28 - d, z), (339.8 + d, -28 - d, z), (339.8 + d, y - 3, z), (339.8, y, z - 6), (339.8, y, ZB + 8.5)],
         D022, cor, 4, "Sensores (I²C), " + t, "pino %d do Raspberry Pi" % n, "placa de ligações, para o ADC e o BNO055", S022)
    b = P("bno055", "p%d" % (k + 1))
    Cabo("bno055_%d" % (k + 1), [(b[0], b[1], ZB - .2), b], D022, cor, 3, "BNO055, " + t, "placa de ligações", "BNO055", S022)
centro = [P("gps_neo8m", "p1")[:1] + (66, CZ0 + 92.1), (291, 66, CZ0 + 92.1), (291, 66, CZ0 + 37), (291, -10.6, CZ0 + 37), (334, -10.6, CZ0 + 37)]
for k, (n, t, cor) in enumerate(((20, "GND", "preto"), (17, "3,3 V", "vermelho"), (10, "TX do GPS para RX do Pi", "amarelo"), (8, "RX do GPS para TX do Pi", "verde"))):
    q = paralelo(centro, (k - 1.5) * 1.45, 0)
    p, b = P("gps_neo8m", "p%d" % (k + 1)), P("fichas_GPIO", "p%d" % n)
    Cabo("gps_%d" % (k + 1), [p] + q[1:-1] + [(b[0], q[-1][1], q[-1][2]), (b[0], b[1], q[-1][2] - .5), b], D022, cor, 5,
         "GPS, " + t, "GPS", "pino %d do Raspberry Pi" % n, S022)
for k, (n, t, cor) in enumerate((("corte BB", "corte de bombordo", "azul"), ("corte EB", "corte de estibordo", "azul"), ("GND", "GND", "preto"))):
    a, x = P("radio_LoRa32_868", n), 379 - 2.54 * k
    Cabo("radio_%d" % (k + 1), [a, (a[0], 53, a[2]), (a[0], 53, a[2] - 9), (x, 45, a[2] - 15), (x, 45, ZB + 8.5)], D022, cor, 4,
         "Placa de rádio, " + t, "placa de rádio", "placa de ligações", S022)
a, b = P("usb_esp32", "cabo"), P("usb_pi_esp32", "cabo")
Cabo("cabo_USB_esp32", [a, (352, -35, a[2]), (363, -45, CZ0 + 37), (427, -45, CZ0 + 37), (427, -45, b[2]), b], 3.6, "borracha", 10,
     "Cabo USB de 15 cm", "Raspberry Pi (USB 3)", "ESP32 dos motores")
a, b = P("usb_radio", "cabo"), P("usb_pi_radio", "cabo")
Cabo("cabo_USB_radio", [a, (433, a[1], a[2]), (433, a[1], CZ0 + 40), (450, 48, CZ0 + 40), (450, -63, CZ0 + 40), (450, -63, b[2]), b], 3.6, "borracha", 10,
     "Cabo USB de 30 cm", "Raspberry Pi (USB 2)", "placa de rádio LoRa")
a, b = P("rabicho_SMA", "cabo"), P("antena_passagem_SMA", "cabo")
Cabo("cabo_da_antena", [a, (307, a[1], a[2]), (307, 67, CZ0 + 77), (434, 67, CZ0 + 77), (444, 52.5, CZ0 + 74), (444, 52.5, b[2]), b], 2.6, "borracha", 7,
     "Extensão da antena, SMA", "placa de rádio LoRa", "passagem SMA no costado")

# ================================================================ cascos ===
# caixa -> TR4 -> travessa oca -> TR5 e P3 -> canal na espuma -> cavidade do motor
CAMINHO_SINAIS = [(425.5, 30, BUC_Z), (485, 30, BUC_Z), (485, 84, BUC_Z), (485, 84, 130), (505, 86, 130), (592, 94, 130), (612, 97.4, 133), (624.5, 97.4, 133)]
FIOS = (("amarelo", "sinal do ESC"), ("preto", "GND do ESC"), ("azul", "ordem de corte"), ("branco", "GND da ordem de corte"),
        ("vermelho", "tensão da bateria"), ("verde", "reserva"))


# lugar de cada fio à saída da manga, para se abrirem sem se cruzarem (graus, 0 = para fora do barco)
RODA_CAIXA, RODA_CASCO = (210, 150, 270, 90, 330, 30), (90, 30, 330, 270, 150, 210)


def roda(ang, r=1.32):
    """posição de um fio dentro do cabo: 6 em roda, à volta do meio"""
    return r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))


for lado, sy, nome_lado in (("EB", 1, "estibordo"), ("BB", -1, "bombordo")):
    e = sy < 0
    gpio, canal = ("GPIO19", "A1") if sy > 0 else ("GPIO18", "A0")

    def K(nome, *args, **kw):
        return Comp("%s_%s" % (nome, lado), *args, espelho=e, **kw)

    def Q(nome, porta):                               # porta de um componente do casco, nas cotas de estibordo
        x, y, z = COMPS["%s_%s" % (nome, lado)].portas[porta]
        return (x, y * sy, z)

    def F(nome, pontos, *args, **kw):
        return Cabo("%s_%s" % (nome, lado), pontos, *args, espelho=e, **kw)

    # ---- o cabo de 6 fios e as suas duas pontas
    F("cabo_6_fios", CAMINHO_SINAIS, 4.5, "manga", 14, "Cabo de 6 fios, %s" % nome_lado, "caixa estanque", "zona do motor", "6 × 0,22 mm², Ø4,5")

    # ---- bateria do motor, fusível e fichas (alojamento X 258,5..423,5, |Y| 92..154)
    c = K("LiPo_3S_5000", "Bateria do motor, LiPo 3S 5000 mAh", "Medidas estimadas pelo peso (328 g); cabe até 155 × 48 × 35.", o=(276, 100, 80))
    lipo(c, 142, 46, 28, "LiPo 3S 5000 mAh\n11,1 V · motor", "e2542b", "ffffff")
    c.porta("+", (0, 28.5, 14)).porta("-", (0, 17.5, 14))
    for k in range(4):
        c.porta("b%d" % k, (0, 6 + 1.6 * k, 14))
    c = K("ficha_XT90_bateria", "Fichas XT90 da bateria do motor", "Desliga-se aqui para tirar a bateria e carregar fora do barco.", o=(318, 123, 115.6))
    ficha_xt(c, XT90)
    c = K("ficha_de_equilibrio", "Ficha de equilíbrio da bateria", "Só serve para carregar.", o=(284, 104.4, 108.2))
    c.caixa("ficha", 0, 12, -4.6, 4.6, 0, 5.4, "branco", r=.5)
    for k in range(4):
        c.porta("b%d" % k, (.8, -2.4 + 1.6 * k, 2.7))
    c = K("fusivel_motor", "Fusível de 30 A do motor", "Em linha, no positivo e junto à bateria. O valor final decide-se depois de medir a corrente.", o=(353, 128.5, 110.1))
    fusivel_linha(c, 30, "verde")
    for s, y, n, cor in (("+", 128.5, "mais", "vermelho"), ("-", 117.5, "menos", "preto")):
        a, b = Q("LiPo_3S_5000", s), Q("ficha_XT90_bateria", "f" + s)
        F("bateria_%s" % n, [a, (264.6, y, a[2]), (264.6, y, b[2]), b], 5, cor, 10.8, "Cabo da bateria do motor (%s)" % s.replace("-", "−"), "bateria do motor", "ficha XT90", "da própria bateria")
    for k, cor in enumerate(("preto", "branco", "amarelo", "vermelho")):
        a, b = Q("LiPo_3S_5000", "b%d" % k), Q("ficha_de_equilibrio", "b%d" % k)
        F("equilibrio_%d" % (k + 1), [a, (268 - .3 * k, a[1], a[2]), (268 - .3 * k, b[1], b[2]), b], 1.3, cor, 6, "Fios de equilíbrio", "bateria do motor", "ficha de equilíbrio", "da própria bateria")

    # ---- chave de corte no convés (rasgo D)
    w, h = CHAVE_FURO
    base = (box(CHAVE_X - 13, CHAVE_Y - 22, 146, 26, 44, 3).edges("|Z").fillet(4)
            .union(box(CHAVE_X - 8.3, CHAVE_Y - 13.6, 149, 16.6, 27.2, 7).edges("|Z").fillet(2))
            .cut(box(CHAVE_X - w / 2, CHAVE_Y - h / 2, 130, w, h, 40)))
    base = base.cut(cq.Workplane("XY").workplane(offset=140).pushPoints([(CHAVE_X, CHAVE_Y - 18), (CHAVE_X, CHAVE_Y + 18)]).circle(1.6).extrude(20))
    c = K("chave_base", "Base impressa da chave de corte (proposta)", "Tapa o rasgo do convés e segura a tomada. Medir a XT90-S antes de imprimir.")
    c.solido("base", base, "laranja")
    for y in (-18, 18):
        parafuso(c, (CHAVE_X, CHAVE_Y + y, 149))
    c = K("chave_tomada", "Tomada da chave de corte (XT90-S fêmea)", "Os dois fios são positivos. Sem a chave, o motor e o relé ficam sem energia.", o=(CHAVE_X, CHAVE_Y, 158), x=(0, 0, 1), z=(-1, 0, 0))
    ficha_xt(c, XT90, macho=False, cores=("vermelho", "vermelho"), verde=True)
    c = K("chave_de_corte", "Chave de corte (loop key)", "Puxar tira a energia ao motor deste casco. Tirar sempre antes de mexer nos jatos.", o=(CHAVE_X, CHAVE_Y, 158), x=(0, 0, 1), z=(-1, 0, 0))
    ficha_xt(c, XT90, femea=False, cores=("vermelho", "vermelho"))
    a, b = Q("chave_de_corte", "m-"), Q("chave_de_corte", "m+")
    F("arco_da_chave", [a, (a[0], a[1], a[2] + 24), (b[0], b[1], b[2] + 24), b], D6, "vermelho", 9, "Arco da chave de corte", "contacto 1", "contacto 2", S6)

    # ---- painel do motor (PROPOSTA): uma chapa de 150 x 80 com tudo preso, que entra pela escotilha
    c = K("painel_motor", "Painel do motor (proposta)", "Chapa de 150 × 80 × 4 com o módulo, o relé e o ESC. Monta-se na bancada e entra ao alto pela escotilha.")
    c.caixa("chapa", 617, 767, 89.5, 93.5, 58, 138, "tabuleiro", r=.8)
    for x, z in ((621.5, 62.5), (762.5, 62.5), (762.5, 133.5), (680, 133.5)):
        parafuso(c, (x, 93.5, z), "y", 6, 1.6)
    c = K("modulo_MOSFET", "Módulo que liga o relé", "MOSFET com optoacoplador: recebe a ordem da placa de rádio e dá corrente à bobina.", o=(635.4, 98.6, 112), x=(0, 0, -1), z=(0, 1, 0))
    modulo_mosfet(c)
    espacadores(c, ((3, 1.6), (27, 1.6), (3, 16.4), (27, 16.4)), -5.1, -1.6, d=3.4)
    c = K("rele_80A", "Relé de 80 A", "Corta o positivo do motor quando a rádio manda ou se perde. Terminais 30, 87, 85 e 86 em posição aproximada.", o=(661.5, 107.6, 108), x=(0, 0, 1), z=(-1, 0, 0))
    rele_80a(c)
    c = K("ESC_40A", "ESC de 40 A do motor", "Transforma a corrente da bateria nas três fases do motor. Medidas de anúncio; pesa 45 g.", o=(684, 93.5, 93), z=(0, 1, 0))
    esc_40a(c)
    c = K("resistencia_10k", "Resistência de 10 kΩ", "Castanho, preto, preto, vermelho, castanho. Fica no casco para o fio fino nunca levar a bateria direta.")
    resistencia(c, "resistência", (688, 98.4, 119.5), "z", "10 kΩ")
    c.cil("emenda", (682, 98.6, 108), "x", 6, 12, "vermelho").cil("emenda", (688, 98.4, 110), "z", 2, 4, "vermelho").cil("emenda", (688, 98.4, 125), "z", 2, 5, "vermelho")
    c.porta("fio5", (688, 98.4, 129))
    c = K("emenda_negativo", "Emenda no negativo do motor", "Soldada e com manga: dá o GND à saída do módulo.")
    c.cil("manga", (661, 132.5, 121.9), (1, 0, 3.5 / 60), 6, 14, "preto").porta("fio", (668, 132.5, 120.4))
    c = K("diodo", "Díodo 1N4007", "Protege o módulo quando a bobina desliga. A risca fica do lado do positivo (86).")
    c.cil("díodo", (683.5, 107.6, 105.4), "z", 2.8, 5.2, "preto").cil("díodo", (683.5, 107.6, 109), "z", 2.88, .8, "metal", fino=True)
    for z0, z1 in ((99.4, 105.4), (110.6, 116.6)):
        c.cil("díodo", (683.5, 107.6, z0), "z", .8, z1 - z0, "metal", fino=True)
    for z in (99.4, 116.6):
        c.cil("díodo", (677, 107.6, z), "x", .8, 6.9, "metal", fino=True)
    c = K("ficha_ESC", "Ficha de sinal do ESC", "Só se usam dois fios: sinal e GND. O vermelho (5 V do ESC) fica isolado.", o=(702, 104, 131))
    c.caixa("ficha", 0, 14, -3.9, 3.9, -1.4, 1.4, "preto", r=.3)
    for k in (-1, 1):
        c.cil("pinos com manga", (-9, 2.54 * k, 0), "x", 2, 9.5, "preto")
        c.porta("fio%d" % (1 if k < 0 else 2), (-8, 2.54 * k, 0))
    for k, n in ((-1, "s"), (0, "5v"), (1, "g")):
        c.porta(n, (13, 1.4 * k, 0))
    c = K("ponta_isolada", "Fio de reserva, ponta isolada")
    c.cil("manga", (650, 93.9 + 1.2, 131.4), "x", 2.2, 7, "preto").porta("fio6", (651, 95.1, 131.4))
    c = K("abracadeiras", "Abraçadeira do cabo", "Aguenta o puxão para os fios finos não fazerem força.")
    c.solido("abraçadeira", cq.Workplane("YZ").center(97.4, 133).circle(3.5).circle(2.3).extrude(5).union(
        cq.Workplane("YZ").center(94.7, 129.4).rect(2.4, 5).extrude(5)).translate((617.4, 0, 0)), "preto")

    # ---- potência no casco: fusível -> chave -> relé -> ESC, e o negativo direto
    a, b = Q("ficha_XT90_bateria", "m+"), Q("fusivel_motor", "a")
    F("potencia_1", [a, b], D6, "vermelho", 8, "Positivo do motor", "ficha XT90", "fusível de 30 A", S6)
    a, b = Q("fusivel_motor", "b"), Q("chave_tomada", "f-")
    F("potencia_2", [a, (402, a[1], a[2]), (420, b[1], 116), (b[0], b[1], 116), b], D6, "vermelho", 11, "Positivo do motor", "fusível de 30 A", "chave de corte, contacto 1", S6)
    a, b = Q("chave_tomada", "f+"), Q("rele_80A", "30")
    F("potencia_3", [a, (a[0], a[1], 116), (543, a[1], 116), (562, 139.5, 116), (640, 139.5, 116), (703, 139.5, 110), (703, b[1], b[2]), b], D6, "vermelho", 11.4,
      "Positivo do motor", "chave de corte, contacto 2", "relé, terminal 30", S6)
    a, b = Q("rele_80A", "87"), Q("ESC_40A", "+")
    F("potencia_4", [a, (774, a[1], a[2]), (774, b[1], b[2]), b], D6, "vermelho", 10, "Positivo do motor, já cortado", "relé, terminal 87", "ESC (+)", S6)
    a, b = Q("ficha_XT90_bateria", "m-"), Q("ESC_40A", "-")
    F("potencia_menos", [a, (398, a[1], a[2]), (420, 132.5, 120.5), (640, 132.5, 120.5), (700, 132.5, 124), (740, b[1], 118), (782, b[1], 118), (782, b[1], b[2]), b],
      D6, "preto", 14, "Negativo do motor", "ficha XT90", "ESC (−)", S6)

    # ---- comando do relé
    a, b = Q("modulo_MOSFET", "carga"), Q("rele_80A", "85")
    F("bobina_85", [a, (a[0], a[1] + .6, 74.5), (a[0] + 12, 107.6, 74), (689.5, 107.6, 74), (689.5, 107.6, b[2]), b], D075, "azul", 5, "Bobina do relé", "módulo (LOAD)", "relé, terminal 85", S075)
    a, b = Q("modulo_MOSFET", "+"), Q("rele_80A", "86")
    F("bobina_86", [a, (a[0], a[1] + 1.4, 79), (a[0] + 12, 112, 78.5), (696, 112, 78.5), (696, 107.6, 98), (696, 107.6, b[2]), b], D075, "vermelho", 5, "Bobina do relé e alimentação do módulo", "relé, terminal 86", "módulo (+)", S075)
    a, b = Q("rele_80A", "30"), Q("rele_80A", "86")
    F("ponte_30_86", [(a[0] - .5, a[1], a[2] + 3.6), (690.5, a[1], a[2] + 3.6), (690.5, b[1] + 1.4, b[2] + 1.7), (b[0] - .5, b[1] + 1.4, b[2] + 1.7)], D075, "vermelho", 4, "Ponte entre o 30 e o 86", "relé, terminal 30", "relé, terminal 86", S075)
    a = Q("modulo_MOSFET", "-")
    F("modulo_menos", [a, (a[0], a[1], 70), (a[0] + 13, 116.5, 69.5), (668, 116.5, 69.5), (668, 132.5, 86), (668, 132.5, 120.4)], D075, "preto", 6, "GND da saída do módulo", "módulo (−)", "negativo do motor", S075)

    # ---- motor: três fases com fichas de bala
    c = K("fichas_das_fases", "Fichas de bala do motor", "Três fases. Trocar duas entre si inverte o sentido de rotação.")
    motor = ((764.2, 113.4, 24.5), (764.2, 117, 30.5), (764.2, 120.6, 24.5))
    for k, (n, cor, x, z, y) in enumerate((("A", "vermelho", 661, 24, 101), ("B", "azul", 668.5, 32, 105), ("C", "preto", 675.5, 40, 109))):
        c.cil("fase " + n, (692, y, z), "x", 6.2, 13, cor).cil("fase " + n, (705.4, y, z), "x", 6.2, 13, cor)
        c.cil("fase " + n, (704.9, y, z), "x", 4.4, .6, "ouro", fino=True)
        a = Q("ESC_40A", n)
        F("fase_%s1" % n, [a, (x, a[1], a[2]), (x, y, z), (694, y, z)], 3.6, cor, 9, "Fase %s do motor" % n, "ESC", "ficha de bala", "do próprio ESC")
        F("fase_%s2" % n, [(716.5, y, z), (728, y, z), (752, motor[k][1], motor[k][2]), motor[k]], 3.2, cor, 12, "Fase %s do motor" % n, "ficha de bala", "motor", "do próprio motor")

    # ---- sinal do ESC: a ficha que já vem no ESC
    for k, (n, cor, t) in enumerate((("s", "branco", "sinal"), ("5v", "vermelho", "5 V, isolado e sem uso"), ("g", "preto", "GND"))):
        a, b, d = Q("ESC_40A", "sinal"), Q("ficha_ESC", n), 1.4 * (k - 1)
        F("sinal_ESC_%d" % (k + 1), [(a[0], a[1], a[2] - d), (a[0], 107.4 + d, a[2] - d), (a[0], 107.4 + d, b[2]), (736, b[1], b[2]), b], D022, cor, 5, "Ficha do ESC, " + t, "ESC", "ficha de sinal", "do próprio ESC")

    # ---- água (percurso POR CONFIRMAR): jato -> ESC -> camisa do motor -> fora
    F("agua_1", [(876, 117, 38), (876, 117, 62), (856, 97.5, 70), (800, 97.5, 70), Q("ESC_40A", "água entra")], 5, "tubo", 14, "Tubo de água (percurso por confirmar)", "jato, por fora", "ESC", "Ø5")
    F("agua_2", [Q("ESC_40A", "água sai"), (781.4, 98, 62), (781.4, 98, 28.5)], 5, "tubo", 13, "Tubo de água (percurso por confirmar)", "ESC", "camisa do motor, bico de entrada", "Ø5")
    F("agua_3", [(786.5, 117, 41.6), (766, 117, 41.6), (766, 137, 70), (814, 137, 70), (820, 137, 58)], 5, "tubo", 15, "Tubo de água (percurso por confirmar)", "camisa do motor, bico Out", "fora do barco", "Ø5")

    # ---- os 6 fios nas duas pontas
    for k, (cor, t) in enumerate(FIOS):
        dy, dz = roda(RODA_CAIXA[k])
        a = P("bornes_%s" % lado, str(k + 1))
        dy *= sy                                      # os bornes de bombordo não são espelhados: 1 fica sempre a bombordo
        q0, q1 = (427, 30 * sy + dy * sy, BUC_Z + dz), (419, 30 * sy + dy * sy * 1.5, BUC_Z + 1.6 + dz * 1.2)
        na_caixa = ("ESP32, %s" % gpio, "GND", "placa de rádio, corte de %s" % nome_lado, "GND", "ADC, entrada %s, com 2 kΩ para o GND" % canal, "sem uso")[k]
        no_casco = ("sinal da ficha do ESC", "GND da ficha do ESC", "sinal do módulo do relé", "GND do sinal do módulo", "10 kΩ ligados depois do relé", "sem uso, ponta isolada")[k]
        titulo = "Fio %d, %s: %s" % (k + 1, cor, t)
        Cabo("fio%d_caixa_%s" % (k + 1, lado), [q0, q1, (404, a[1], a[2] + .4), a], D022, cor, 9, titulo, na_caixa, no_casco, S022)
        dy, dz = roda(RODA_CASCO[k])
        i0, i1 = (623, 97.4 + dy, 133 + dz), (629, 97.4 + dy * 1.6, 133 + dz * 1.5)
        fim = (Q("ficha_ESC", "fio1"), Q("ficha_ESC", "fio2"), Q("modulo_MOSFET", "sinal"), Q("modulo_MOSFET", "gnd sinal"),
               Q("resistencia_10k", "fio5"), Q("ponta_isolada", "fio6"))[k]
        meio = ([(652, 99.6, 134.6), (684, fim[1], fim[2])], [(652, 103, 133), (684, fim[1], fim[2])],
                [(fim[0], fim[1], 122)], [(fim[0], fim[1], 122)],
                [(652, 96, 135.6), (fim[0], fim[1], 135.6)], [(642, 95.1, 131.4)])[k]
        if k in (2, 3):
            i0, i1 = (623.4, 97.4 + dy, 133 + dz), (625 + 2.6 * (k == 2), 99 + dy * .6, 130.6)
        F("fio%d_casco" % (k + 1), [i0, i1] + meio + [fim], D022, cor, 5, titulo, na_caixa, no_casco, S022)


# ============================================================ saída =======
def montagem(fino=False):
    """um conjunto por componente, com um corpo por cor; sem as peças finas o ficheiro fica leve"""
    asm = cq.Assembly(name="SAILSAFE_eletronica_v1")
    cor = {k: cq.Color(*v[:3], {"vidro": .3}.get(v[3], 1)) for k, v in COR.items()}
    for n, c in COMPS.items():
        grupo, por_cor = cq.Assembly(name=n), {}
        for f in c.formas:
            if fino or not f["fino"]:
                por_cor.setdefault((f["sub"], f["cor"]), []).append(forma_cq(f))
        for k, ((sub, cc), ss) in enumerate(por_cor.items()):
            grupo.add(cq.Compound.makeCompound(ss) if len(ss) > 1 else ss[0], name="%s %d" % (sub, k + 1), color=cor[cc])
        asm.add(grupo)
    fios = cq.Assembly(name="cablagem")
    for n, c in CABOS.items():
        fios.add(c.cq(), name=n, color=cor[c.cor])
    asm.add(fios)
    return asm


def lista_de_fios(ficheiro):
    """uma linha por fio, para cortar e conferir. Comprimento do desenho com 10 % a mais e 20 mm para as pontas;
    o cabo de 6 fios corta-se a 1 m, para sobrar nas duas pontas."""
    with open(ficheiro, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Fio", "De", "Para", "Cor", "Secção", "Comprimento a cortar (mm)", "Casco"])
        for n, c in sorted(CABOS.items(), key=lambda x: ({"_BB": 1, "_EB": 2}.get(x[0][-3:], 0), x[1].titulo)):
            if not c.seccao or c.seccao.startswith("d"):
                continue                                  # vêm com a bateria, o ESC ou o motor
            if n.startswith("fio"):
                continue                                  # pontas do cabo de 6 fios: medem-se no cabo inteiro
            mm = 1000 if n.startswith("cabo_6") else c.comprimento * 1.1 + 20
            w.writerow([c.titulo, c.de, c.para, "transparente" if c.cor == "tubo" else "cinzento" if c.cor == "manga" else c.cor, c.seccao,
                        10 * math.ceil(mm / 10), {"_BB": "bombordo", "_EB": "estibordo"}.get(n[-3:], "caixa")])


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "imprimir"), exist_ok=True)
    asm = montagem()
    asm.export(os.path.join(OUT, "SAILSAFE_eletronica_v1.step"))
    asm.export(os.path.join(OUT, "SAILSAFE_eletronica_v1.glb"), tolerance=.3, angularTolerance=.6)
    lista_de_fios(os.path.join(OUT, "Lista_de_fios.csv"))
    # peças a imprimir, deitadas com a face lisa na mesa
    base = [f for f in COMPS["chave_base_EB"].formas if not f["fino"]][0]["s"]
    for f, s, eixo, ang in (("janela_aro_exterior", aro, (0, 1, 0), 90), ("janela_suporte_camara", sup, (0, 1, 0), -90),
                            ("chave_corte_base", cq.Workplane(base), (1, 0, 0), 0)):
        s = s.rotate((0, 0, 0), eixo, ang)
        b = s.val().BoundingBox()
        s = s.translate((-b.xmin, -b.ymin, -b.zmin))
        cq.exporters.export(s, os.path.join(OUT, "imprimir", f + ".stl"), tolerance=0.02, angularTolerance=0.1)
        print(f, [round(v, 2) for v in (b.xlen, b.ylen, b.zlen)], "válido:", s.val().isValid())
    # corte 2D do acrílico e da junta
    for f, s in (("janela_acrilico_3mm", acr), ("janela_junta_EPDM_1_5mm", junta)):
        v = s.rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90).faces("<Z").val()
        b = v.BoundingBox()
        plano2d = cq.Workplane("XY").add(v.translate(cq.Vector(-b.xmin, -b.ymin, -b.zmin)))
        cq.exporters.export(plano2d, os.path.join(OUT, "imprimir", f + ".dxf"))
    print("escrito", OUT, "-", len(COMPS), "componentes e", len(CABOS), "fios")
