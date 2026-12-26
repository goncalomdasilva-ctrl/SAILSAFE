#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - eletrónica v1: caixa IP66, cascos e toda a cablagem (gerado, não editar à mão).

Dentro da caixa: bateria de 2200, conversor de 5 V, Raspberry Pi, ESP32 dos motores, placa de
rádio, sensores e a janela da câmara. Em cada casco: bateria do motor, fusível, chave de corte,
relé, módulo do relé, ESC e motor. Cada fio começa e acaba num terminal, e tools/confere_eletronica.py
confirma-o, com os choques e os raios de curvatura.

A caixa é a real (caixa_ip66.py, medida em fotografias a 26.12.2026) e o que se imprime em 3D
está em pecas_impressas.py, que também decide onde fica cada coisa dentro da caixa.

Sistema de coordenadas igual ao build_madeira_v8.py (mm): X proa->popa, Y bombordo(-)/estibordo(+),
Z quilha->cima. Convés a z = 146. O casco desenha-se a estibordo e espelha-se para bombordo.

SÃO PROPOSTAS, para o Gonçalo aprovar (não mudam nenhuma ligação elétrica): a arrumação da caixa, a
placa de ligações, o painel do motor, o sítio do interruptor e a base da chave de corte.

Uso:  python3 build_eletronica_v1.py [pasta_de_saida]
Requer: cadquery (pip install cadquery)
"""
import csv
import math
import os
import sys
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caixa_ip66 as cx  # noqa: E402
import pecas_impressas as im  # noqa: E402
from caixa_ip66 import ANTENA, BUCINS, D_LENTE, INTERRUPTOR  # noqa: E402
from pecas_eletronica import (CABOS, COMPS, COR, XT60, XT90, Cabo, Comp, ads1015, antena_gps, bno055, borne,  # noqa: E402
                              conversor_5v, dupont, esc_40a, esp32_devkit, espacadores, ficha_micro, ficha_usb_a, ficha_usb_c,
                              ficha_xt, forma_cq, fusivel_linha, gps_neo8m, lipo, lora32, modulo_mosfet, paralelo, parafuso,
                              raspberry_pi_4, rele_80a, resistencia, wago3)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "eletronica_v1")

# ----------------------------------------------------------- parâmetros ----
CZ0 = cx.Z0                                        # fundo da caixa, por fora; as alturas "h" contam daqui
T = CZ0 + im.T_H                                   # topo do tabuleiro
ZP = CZ0 + im.PI_H                                 # topo da placa do Raspberry Pi
ZB = T + im.PILAR_PLACA + 1.6                      # topo da placa de ligações
ZT = CZ0 + im.PONTE_H + im.E_PONTE                 # topo da ponte dos sensores
AFIM = cq.Vector(0, 0, 1)

# Base impressa da chave de corte, no rasgo D do convés (centro do rasgo).
CHAVE_X, CHAVE_Y = 526.0, 145.0

# Secções e diâmetros por fora dos fios
S6, D6 = "12 AWG (3,3 mm²) ou mais grosso", 4.5
S15, D15 = "1,5 mm²", 3.0
S075, D075 = "0,75 mm²", 2.2
S022, D022 = "0,22 mm²", 1.3


def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))


def furo(face, y, h, d, fora=20, dentro=20):
    return cq.Workplane(cx.parede(face, y, h)).workplane(offset=-dentro).circle(d / 2).extrude(fora + dentro)


def na_parede(nome, titulo, nota, face, y, h):
    """componente preso à parede: x local aponta para fora da caixa, z local para cima"""
    q = cx.parede(face, y, h)
    return Comp(nome, titulo, nota, o=q.origin.toTuple(), x=q.zDir.toTuple(), z=q.yDir.toTuple())


# ------------------------------------------------------------ caixa IP66 --
JANELA = cx.parede("proa", 0, im.LENTE_Y)
corpo = cx.corpo().cut(furo("proa", 0, im.LENTE_Y, D_LENTE))
corpo = corpo.cut(cq.Workplane(JANELA).workplane(offset=-20).pushPoints(im.PARAF).circle(1.6).extrude(40))
for y, h, d in BUCINS + (ANTENA, INTERRUPTOR):
    corpo = corpo.cut(furo("popa", y, h, d))
Comp("caixa_IP66_corpo", "Caixa estanque IP66", "200 × 156 × 100 por fora, na aba. As paredes abrem para cima.").solido("caixa", corpo, "caixa")
Comp("caixa_IP66_tampa", "Tampa da caixa estanque", "Abre para bombordo. A borracha está colada à tampa.").solido(
    "tampa", cx.tampa(), "caixa").solido("borracha", cx.junta(), "manga")
Comp("caixa_IP66_fechos", "Fechos da caixa", "Os dois do lado direito do barco.").solido("fechos", cx.fechos(), "caixa")

# ---------------------------------------------------------------- janela --
JX = dict(o=JANELA.origin.toTuple(), x=JANELA.xDir.toTuple(), z=JANELA.zDir.toTuple())
u_aro = im.E_JUNTA + im.E_ACR
e_sup = im.E_JUNTA_LENTE - cx.PAREDE
u_placa = -cx.PAREDE - e_sup                       # face da frente da placa da câmara = face de dentro do suporte
JUNTA = im.chapa(0, im.E_JUNTA, 3.3).cut(im.vao(0, im.E_JUNTA))
ACRILICO = im.chapa(im.E_JUNTA, im.E_ACR, 3.5)
c = Comp("janela", "Janela da câmara", "Aro e suporte impressos em 3D, acrílico de 3 mm e junta de borracha.", **JX)
c.solido("junta EPDM", JUNTA, "borracha").solido("acrílico", ACRILICO, "acrilico")
c.solido("aro", im.aro().translate((0, 0, u_aro)), "laranja")
c.solido("suporte da câmara", im.suporte_camara().mirror("XY").translate((0, 0, -cx.PAREDE)), "laranja")
u_cab = u_aro + im.E_ARO
c.solido("anilhas vedantes", cq.Workplane("XY").workplane(offset=u_cab).pushPoints(im.PARAF).circle(3.4).circle(1.6).extrude(1), "borracha")
c.solido("parafusos M3 x 20", cq.Workplane("XY").workplane(offset=u_cab + 1).pushPoints(im.PARAF).circle(2.85).extrude(1.9)
         .union(cq.Workplane("XY").workplane(offset=u_cab - 19).pushPoints(im.PARAF).circle(1.5).extrude(20.5))
         .union(cq.Workplane("XY").workplane(offset=u_placa - .4).pushPoints(im.PARAF).polygon(6, 6.35).extrude(2.4)), "metal")

# Camera Module 3: placa 25 x 23,862, furos a 2 mm dos bordos; o ligador da fita está por trás, virado para baixo
cam = (cq.Workplane("XY").workplane(offset=u_placa - 1.1).center(0, 14.4 - 23.862 / 2).rect(25, 23.862).extrude(1.1)
       .cut(cq.Workplane("XY").workplane(offset=u_placa - 3).pushPoints(im.FUROS_CAM).circle(1.1).extrude(6)))
c = Comp("camara", "Câmara (Camera Module 3 Wide)", "Grava a bordo; não entra no controlo do barco.", **JX)
c.solido("placa", cam, "pcb_verde")
c.solido("lente", cq.Workplane("XY").workplane(offset=u_placa).rect(10.8, 10.8).extrude(5.8).union(
    cq.Workplane("XY").workplane(offset=u_placa + 5).circle(3.475).extrude(im.LENTE_H - 5)), "preto")
c.caixa("ligador da fita", -10, 10, -9.15, -3.65, u_placa - 3.8, u_placa - 1.1, "preto", r=.2)
for x, y in im.FUROS_CAM:
    c.cil("porcas M2", (x, y, u_placa - 2.7), "z", 4, 1.6, "metal", fino=True)
c.porta("fita", (0, -9, u_placa - 2.4))

# ------------------------------------------------- o que segura tudo ------
c = Comp("tabuleiro", "Tabuleiro da caixa (impresso em 3D)", "Aparafusa em 6 pinos do fundo da caixa, que não se fura. Monta-se tudo fora e entra de uma vez.")
c.solido("tabuleiro", im.tabuleiro().translate((0, 0, CZ0 + cx.PINO_TOPO)), "laranja")
for x, y in cx.PINOS[:6]:
    c.cil("parafusos", (cx.XM + x, y, T - 2.6), "z", 4, 2.3, "metal", d2=8.4, fino=True)
c = Comp("ponte_dos_sensores", "Ponte dos sensores (impressa em 3D)", "Fica por cima do Raspberry Pi e leva a rádio, o GPS e o BNO055, longe dos fios de potência.")
c.solido("ponte", im.ponte().translate((0, 0, CZ0 + im.PONTE_H)), "laranja")
c = Comp("espacadores_da_ponte", "Espaçadores de latão M2,5 × 20", "Quatro: apertam o Pi ao tabuleiro e seguram a ponte. Latão, porque ferro baralha a bússola.")
for x, y in im.FUROS_PI:
    c.cil("espaçadores", (x, y, ZP), "z", 5, im.ESPACADOR, "latao")
    c.cil("parafusos", (x, y, ZT), "z", 4.6, 1.5, "latao")

# ------------------------------------------------- energia da eletrónica ---
BX0, BX1, BY0, BY1 = im.BAT
BAT = Comp("bateria_eletronica_3S_2200", "Bateria da eletrónica, LiPo 3S 2200 mAh", "Só alimenta a caixa. Nunca se liga às baterias dos motores.",
           o=(BX0, BY1, T), x=(0, -1, 0))
lipo(BAT, 105, 35, 25, "LiPo 3S 2200 mAh\n11,1 V · eletrónica", "eef0f2")
for y in im.FITAS:                                 # duas fitas de velcro de 20 mm, que passam por baixo do tabuleiro
    a, b = BY1 - y - 10, BY1 - y + 10
    for y0, y1, z0, z1 in ((-1.3, 36.3, 25, 26.2), (-1.3, -.1, -2.8, 25), (35.1, 36.3, -2.8, 25), (-1.3, 36.3, -2.8, -1.6)):
        BAT.caixa("fita de velcro", a, b, y0, y1, z0, z1, "vermelho", r=.3)
BAT.porta("+", (0, 20.5, 8.5)).porta("-", (0, 27.5, 16.5))

F60 = Comp("ficha_XT60_eletronica", "Fichas XT60 da bateria de 2200", "É aqui que se desliga a bateria para carregar.", o=(342, 62, T + 8.5), z=(0, 1, 0))
ficha_xt(F60, XT60)
FUS = Comp("fusivel_eletronica", "Fusível de 10 A da eletrónica", "Em linha, no positivo da bateria de 2200.", o=(372, 60.4, T))
fusivel_linha(FUS, 10, "vermelho")

INT = na_parede("interruptor_eletronica", "Interruptor estanque (sítio proposto)", "Liga e desliga a eletrónica por fora, com a caixa fechada.", "popa", *INTERRUPTOR[:2])
INT.caixa("corpo", -26, -cx.PAREDE - .1, -6.5, 6.5, -7, 7, "preto", r=1)
INT.cil("rosca", (-cx.PAREDE - .1, 0, 0), "x", 12, cx.PAREDE + 2.6, "metal").cil("porca", (0, 0, 0), "x", 16, 2.4, "metal")
INT.cil("capa de borracha", (2.4, 0, 0), "x", 14, 4, "borracha", d2=9).cil("alavanca", (6, 0, 0), (1, 0, .32), 6.4, 9, "borracha", d2=5)
for y, n in ((4, "1"), (-4, "2")):
    INT.caixa("terminais", -33, -26, y - 2.4, y + 2.4, -.4, .4, "metal", r=0)
    INT.porta(n, (-30, y, -.3))

DC = Comp("conversor_5V", "Conversor DC-DC de 5 V, 5 A", "O que já tens na bancada: recebe a bateria de 2200 (8 a 32 V) e dá 5 V ao Raspberry Pi. Fica por baixo dele.",
          o=(im.CONV[0], im.CONV[2], T))
conversor_5v(DC)
WG = Comp("wago_5V", "Ligadores WAGO com o condensador", "Os dois que já tens montados: juntam conversor, condensador de 1000 µF e Raspberry Pi. O de bombordo é o +5 V.")
wago3(WG, "+", 311.6, -44.0, T)
wago3(WG, "-", 311.6, -25.2, T)
CAP = Comp("condensador_5V", "Condensador de 1000 µF", "Reservatório para os picos de corrente do Pi.", o=(309.4, -34.2, T + 13.5))
CAP.cil("corpo", (0, 0, 0), "x", 10, 18, "preto").cil("corpo", (-.2, 0, 0), "x", 9.2, .25, "metal", fino=True)
CAP.caixa("corpo", .2, 16, -1.4, 1.4, 4.9, 5.06, "cinza_claro", r=0, fino=True)
CAP.porta("+", (17.8, -2.5, 0)).porta("-", (17.8, 2.5, 0))

# -------------------------------------------------------- Raspberry Pi 4 ---
PX, PY = im.PI
PI = Comp("raspberry_pi_4", "Raspberry Pi 4", "Navegação, GPS, rumo e registo. Alimentado pelos pinos 2 e 4 (+5 V) e 6 (GND).", o=(PX, PY, ZP))
raspberry_pi_4(PI)
FICHAS_PI = Comp("fichas_GPIO", "Fichas nos pinos do Raspberry Pi", "Pinos 1, 3, 5 e 9 para os sensores; 8, 10, 17 e 20 para o GPS.", o=(PX, PY, ZP))
for n in (1, 3, 5, 9, 8, 10, 17, 20):
    x, y, _ = PI.pino(n)
    dupont(FICHAS_PI, "p%d" % n, x, y, 2.6)
SOLDA_PI = Comp("alimentacao_do_Pi", "Entrada de 5 V no Raspberry Pi", "Fios soldados aos pinos, com manga: +5 V no 4 (ponte para o 2) e GND no 6. Nunca ligar o USB-C ao mesmo tempo.", o=(PX, PY, ZP))
for n, cor in ((2, "vermelho"), (4, "vermelho"), (6, "preto")):
    x, y, _ = PI.pino(n)
    SOLDA_PI.cil("p%d" % n, (x, y, 2.6), "z", 2.5, 6.6, cor)
    SOLDA_PI.porta("p%d" % n, (x, y, 8.5))

# ---------------------------------------------------- placa de ligações ---
# placa perfurada de 90 x 70 com o que hoje anda no ar: ESP32 em suportes, um bloco de 6 bornes por
# casco, o ADC, os divisores de tensão e as fichas da rádio e dos sensores.
X0, X1, Y0, Y1 = im.PLACA
PL = Comp("placa_de_ligacoes", "Placa de ligações 90 × 70 (proposta)", "Junta num só sítio o ESP32, os bornes dos dois cascos, o ADC e as resistências. As ligações entre eles são soldadas por baixo.")
FP = im.FUROS_PI[3]                                # um pilar do Pi atravessa a placa: furo de 9 mm
PL.solido("placa perfurada", box(X0, Y0, ZB - 1.6, X1 - X0, Y1 - Y0, 1.6).cut(
    cq.Workplane("XY").workplane(offset=ZB - 5).center(*FP).circle(4.5).extrude(9)), "perfurada")
for x, y in im.FUROS_PLACA:
    parafuso(PL, (x, y, ZB))
PL.cil("barra de GND", (397.6, Y0 + 7, ZB + .5), "y", 1, 54, "metal")

for lado, y0 in (("BB", Y0 + 15.7), ("EB", Y0 + 46.3)):
    B = Comp("bornes_%s" % lado, "Bornes do cabo de %s" % ("bombordo" if lado == "BB" else "estibordo"),
             "Dois blocos de 3, de 5 mm. 1 sinal do ESC · 2 GND · 3 corte · 4 GND · 5 tensão · 6 reserva")
    borne(B, "borne", 400, y0, 6, 5.0, ZB, nomes=["1", "2", "3", "4", "5", "6"])

ESP = Comp("esp32_motores", "ESP32 dos motores", "Recebe ordens do Pi por USB e gera o sinal dos dois ESCs. Encaixa em suportes.", o=(341, Y0 + 36.5, ZB + 10.1))
esp32_devkit(ESP)
ADC = Comp("ads1015", "ADC ADS1015", "Mede as três baterias: A0 bombordo, A1 estibordo, A2 a de 2200.", o=(359, Y0 + 51.4, ZB + 5.7), x=(0, 1, 0))
ads1015(ADC)
DIV = Comp("divisores_de_tensao", "Resistências e condensadores dos divisores", "2 kΩ para o GND em cada leitura e os 10 kΩ da bateria de 2200; 1 µF para tirar o ruído.")
for y, valor in ((53.6, "2 kΩ"), (57.6, "2 kΩ"), (61.6, "2 kΩ"), (65.6, "10 kΩ")):
    resistencia(DIV, "%s" % valor, (380.4, Y0 + y, ZB + 1.7), "x", valor, pe=ZB)
for y in (Y0 + 53.6, Y0 + 57.6, Y0 + 61.6):
    DIV.caixa("1 µF", 388.4, 393, y - 1.3, y + 1.3, ZB + .8, ZB + 6.4, "ceramica", r=.8)
    for dx in (-1.27, 1.27):
        DIV.cil("1 µF", (390.7 + dx, y, ZB), "z", .6, 1.2, "metal", fino=True)
DIV.cil("entrada da 2200", (389.6, Y0 + 66.6, ZB), "z", 2.6, .9, "metal").porta("bat", (389.6, Y0 + 66.6, ZB + .7))


def ligador(nome, titulo, nota, x0, n):
    """ficha branca de n vias, em fila ao longo de x; portas "1".."n" da proa para a popa"""
    c = Comp(nome, titulo, nota)
    c.caixa("ligador", x0, x0 + 2.54 * n + 2.4, Y0 + 12.8, Y0 + 18.4, ZB, ZB + 9.5, "branco", r=.4)
    for k in range(n):
        c.porta("%d" % (k + 1), (x0 + 2.47 + 2.54 * k, Y0 + 15.6, ZB + 8.5))
    return c


ligador("ligador_sensores", "Entrada dos sensores (I²C)", "3,3 V, dados, relógio e GND, do Raspberry Pi para o ADC e o BNO055.", 338.2, 4)
ligador("ligador_radio", "Entrada da placa de rádio", "Corte de bombordo, corte de estibordo e GND.", 351.2, 3)
ligador("ligador_bno", "Saída para o BNO055", "3,3 V, dados, relógio e GND.", 361.6, 4)

# ---------------------------------------------- em cima da ponte: rádio, GPS e rumo
BNO = Comp("bno055", "BNO055 (rumo)", "Aparafusado à ponte, a 3,5 cm do conversor e longe dos fios dos motores, por causa do campo magnético.",
           o=(*im.BNO, ZT + im.APOIO_BNO + 1.6))
bno055(BNO)
for x, y in ((2.5, 4.5), (17.5, 4.5), (2.5, 24), (17.5, 24)):
    parafuso(BNO, (x, y, 0), d=3.8, h=1.2, cor="branco")

GPS = Comp("gps_neo8m", "GPS NEO-M8N", "Placa GY-GPSU3-NEO. A antena está por cima, no seu suporte.", o=(*im.GPS, ZT + im.APOIO_GPS + 1.6))
gps_neo8m(GPS)
ZA = ZT + im.APOIO_GPS + 1.6 + im.PERNA_GPS        # face de baixo da mesa da antena
c = Comp("suporte_antena_gps", "Suporte da antena GPS (impresso em 3D)", "Mesa com 4 pernas, presa pelos mesmos parafusos da placa do GPS.")
c.solido("mesa", im.suporte_antena_gps().rotate((0, im.GPS[1] + 12.5, 0), (1, im.GPS[1] + 12.5, 0), 180).translate((0, 0, ZA + 2.4)), "laranja")
for x, y in im.FUROS_GPS:
    c.cil("parafusos M3", (x, y, ZA + 2.4), "z", 5.4, 1.6, "metal", fino=True)
ANT_GPS = Comp("antena_gps", "Antena GPS", "O ponto mais alto da caixa, a 1 cm da tampa. O plástico não a tapa.", o=(im.GPS[0] + 22, im.GPS[1] + 12.5, ZA + 2.5), x=(0, -1, 0))
antena_gps(ANT_GPS)

LORA = Comp("radio_LoRa32_868", "Placa de rádio LoRa 868 MHz", "Recebe as coordenadas e a ordem de corte. É outra placa, não o ESP32 dos motores.",
            o=(*im.LORA, ZT + im.APOIO_LORA + 1.6), x=(-1, 0, 0))
lora32(LORA)
for x, y in ((5, 3), (59, 3), (5, 24), (59, 24)):
    parafuso(LORA, (x, y, 0), d=3.8, h=1.2)
for k, n in ((11, "corte BB"), (10, "corte EB"), (9, "GND")):
    LORA.porta(n, (8 + 2.54 * k, 1.3, 0))

# --------------------------------------------------- antena LoRa e bucins --
c = na_parede("antena_passagem_SMA", "Passagem da antena na parede de trás", "", "popa", *ANTENA[:2])
c.cil("passagem", (-cx.PAREDE - 1, 0, 0), "x", 6.2, cx.PAREDE + 13, "ouro").cil("passagem", (0, 0, 0), "x", 9.2, 2.5, "ouro")
c.cil("traseira", (-cx.PAREDE - 10.5, 0, 0), "x", 6.4, 10, "ouro").porta("cabo", (-cx.PAREDE - 10, 0, 0))
AX = cx.XM + cx.meia(ANTENA[1])[0] + 14.5
haste = (box(AX - 5.5, -5, CZ0 + ANTENA[1] - 7, 11, 10, 12)
         .union(cq.Workplane("XY").circle(6.45).extrude(183).translate((AX, 0, CZ0 + ANTENA[1] + 5))))
Comp("antena_LoRa_868", "Antena LoRa 868 MHz", "Nunca ligar a placa de rádio sem antena.").solido("antena", haste, "preto")

# Bucins PG7, montados ao contrário: corpo e aperto por dentro, só a porca por fora, porque
# entre a caixa e a travessa há 13 mm. O furo só fica tapado com o cabo apertado.
for (y, h, d), lado in zip(BUCINS, ("BB", "EB")):
    c = na_parede("bucim_PG7_cabo_%s" % lado, "Bucim PG7", "Aperta e veda o cabo no furo da caixa. O corpo fica por dentro.", "popa", y, h)
    f = cq.Workplane("YZ").workplane(offset=-cx.PAREDE - 1.5)
    c.solido("corpo", f.polygon(6, 19).circle(3.4).extrude(-5).union(f.workplane(offset=-5).circle(8.9).circle(3.4).extrude(-13).faces("<X").edges("%CIRCLE").chamfer(1.4))
             .union(f.circle(6.2).circle(3.4).extrude(13)), "branco")
    c.solido("vedante", f.workplane(offset=-17).circle(3.4).circle(2.3).extrude(10), "borracha")
    c.solido("anel", f.circle(9.2).circle(6.3).extrude(1.5), "borracha")
    c.solido("porca", cq.Workplane("YZ").polygon(6, 19).circle(6.3).extrude(5), "branco")

# Duas cintas com fivela, da T1 à T2 por cima da tampa: não deixam a caixa levantar.
c = Comp("cintas_da_caixa", "Cintas da caixa (proposta)", "Duas cintas de 20 mm com fivela, aparafusadas às travessas. Não deixam a caixa levantar nem a tampa abrir.")
for y in (-60, 60):
    linha = [(212, 186.8), (236, 186.8), (252.4, 224.6), (252.5, 233.8), (258, 251), (449.5, 251), (455, 233.8), (455.1, 224.6), (471.5, 186.8), (495, 186.8)]
    fora = cq.Workplane("XZ").workplane(offset=-(y + 10)).polyline(linha).offset2D(.7).extrude(20)
    c.solido("cinta", fora, "borracha")
    c.caixa("fivela", 338, 370, y - 13, y + 13, 251.6, 255.4, "preto", r=1.2).caixa("fivela", 345, 363, y - 10, y + 10, 255.4, 258.4, "cinza", r=1)
    for x in (222, 485):
        c.cil("parafusos", (x, y, 187.6), "z", 12, 1.2, "metal").cil("parafusos", (x, y, 188.8), "z", 7, 2, "metal", d2=4)

# ------------------------------------------------- fichas dos cabos USB ----
U_ESP = Comp("usb_esp32", "Ficha USB-C do ESP32", o=(339.4, Y0 + 36.5, ZB + 11.7), x=(-1, 0, 0))
ficha_usb_c(U_ESP)
U_LORA = Comp("usb_radio", "Ficha micro-USB da placa de rádio", o=(im.LORA[0] + 1, im.LORA[1] - 13.5, ZT + im.APOIO_LORA + 3.1))
ficha_micro(U_LORA)
for n, y, t in (("usb_pi_esp32", 27, "do ESP32 dos motores"), ("usb_pi_radio", 9, "da placa de rádio")):
    ficha_usb_a(Comp(n, "Ficha USB no Pi, " + t, o=(PX + 87.7, PY + y, ZP + 4.6)))
P_SMA = Comp("rabicho_SMA", "Ficha do cabo da antena", o=(im.LORA[0] - 72.8, im.LORA[1] - 13.5, ZT + im.APOIO_LORA + 3), x=(-1, 0, 0))
P_SMA.cil("ficha", (0, 0, 0), "x", 8, 7, "ouro").cil("ficha", (7, 0, 0), "x", 5, 4, "borracha").porta("cabo", (10, 0, 0))


# ================================================================ cabos ===
def P(comp, porta):
    return COMPS[comp].portas[porta]


# Fita da câmara: 15 vias, 16 mm. Desce da câmara, dobra a 45° para bombordo junto à parede da frente, dobra
# outra vez para cima ao pé da ponta da bateria e segue por baixo da ponte até ao Pi. Assim a bateria sai sem a tirar.
FX, FZ = P("camara", "fita")[0] - .3, CZ0 + 53
YD, YPI, XPI = -46.5, PY + 11.5, PX + 46.5
FITA = Comp("fita_da_camara", "Fita da câmara (15 vias, 30 cm)", "Da câmara à entrada CAMERA do Raspberry Pi. Dobra-se a 45°, sem vincar. A de 20 cm que vem com a câmara chega à justa.")
FITA.solido("fita", cq.Workplane(cq.Plane(origin=(FX, 0, CZ0), xDir=(0, 1, 0), normal=(1, 0, 0))).polyline(
    [(-8, 42), (8, 42), (8, 36), (-8, 20), (YD + 8, 20), (YD - 8, 36), (YD - 8, 48), (YD + 8, 48), (YD + 8, 36), (-8, 36)]).close().extrude(.3), "fita")
FITA.caixa("ponta", FX - .1, FX + .4, -8, 8, CZ0 + 36.5, CZ0 + 43, "azul", r=0, fino=True)


def dobra(x, z, y, s):
    """quarto de volta suave da fita, raio 5: s = 1 sobe e vira para a popa, s = -1 vem da proa e desce"""
    p = cq.Workplane(cq.Plane(origin=(x, y - 8, z), xDir=(1, 0, 0), normal=(0, -1, 0)))
    a, b = 5.15, 4.85
    anel = p.circle(a).circle(b).extrude(-16)
    return anel.intersect(cq.Workplane("XY").box(6, 40, 6, centered=False).translate((x - 6 if s > 0 else x, y - 20, z)))


FITA.solido("fita", dobra(FX + 5.15, FZ - 5, YD, 1), "fita").solido("fita", dobra(XPI - 5, FZ - 5, YPI, -1), "fita")
FITA.solido("fita", cq.Workplane("XY").workplane(offset=FZ - .15).polyline(
    [(FX + 5.1, YD - 8), (322, YD - 8), (XPI - 5, YPI - 8), (XPI - 5, YPI + 8), (322, YD + 8), (FX + 5.1, YD + 8)]).close().extrude(.3), "fita")
FITA.caixa("fita", XPI - .15, XPI + .15, YPI - 8, YPI + 8, ZP + 5, FZ - 5, "fita", r=0)
FITA.caixa("ponta", XPI - .3, XPI + .3, YPI - 8, YPI + 8, ZP + 6.3, ZP + 6.9, "azul", r=0, fino=True)

# ---- energia: bateria -> XT60 -> fusível -> interruptor -> conversor -> WAGO -> Pi
a, b = P("bateria_eletronica_3S_2200", "+"), P("ficha_XT60_eletronica", "f+")
Cabo("bat2200_mais", [a, (a[0], 62, a[2]), (a[0] + 14, 62, b[2]), b], D15, "vermelho", 8, "Positivo da bateria de 2200", "bateria de 2200 (+)", "ficha XT60", S15)
a, b = P("bateria_eletronica_3S_2200", "-"), P("ficha_XT60_eletronica", "f-")
Cabo("bat2200_menos", [a, (a[0], 62, a[2]), (a[0] + 14, 62, b[2]), b], D15, "preto", 8, "Negativo da bateria de 2200", "bateria de 2200 (−)", "ficha XT60", S15)
a, b = P("ficha_XT60_eletronica", "m+"), P("fusivel_eletronica", "a")
Cabo("eletronica_mais_1", [a, b], D15, "vermelho", 6, "Positivo da eletrónica", "ficha XT60", "fusível de 10 A", S15)
a, b = P("fusivel_eletronica", "b"), P("interruptor_eletronica", "1")
Cabo("eletronica_mais_2", [a, (b[0], a[1], a[2]), (b[0], a[1], a[2] + 12), (b[0], b[1], b[2] - 12), b], D15, "vermelho", 5.4,
     "Positivo da eletrónica", "fusível de 10 A", "interruptor", S15)
a, b = P("interruptor_eletronica", "2"), P("conversor_5V", "in+")
Cabo("eletronica_mais_3", [a, (a[0], a[1], CZ0 + 37.5), (416, b[1], CZ0 + 37.5), (416, b[1], b[2]), b], D15, "vermelho", 5.6,
     "Positivo da eletrónica", "interruptor", "conversor de 5 V (entrada +)", S15)
a, b = P("ficha_XT60_eletronica", "m-"), P("conversor_5V", "in-")
Cabo("eletronica_menos", [a, (368, 62, a[2]), (374, 62, CZ0 + 37.8), (411, 62, CZ0 + 37.8), (411, b[1], CZ0 + 37.8), (411, b[1], b[2]), b], D15, "preto", 5.2,
     "Negativo da eletrónica", "ficha XT60", "conversor de 5 V (entrada −)", S15)
for s, cor, t in (("+", "amarelo", "+5 V"), ("-", "preto", "GND")):
    a, b = P("conversor_5V", "out" + s), P("wago_5V", s + ("3" if s == "+" else "1"))
    Cabo("5V_conversor_" + ("mais" if s == "+" else "menos"), [a, b], D075, cor, 4, "Saída do conversor, " + t, "conversor de 5 V (saída)", "WAGO " + t, "do próprio conversor")
    a, b = P("condensador_5V", s), P("wago_5V", s + "2")
    Cabo("condensador_" + ("mais" if s == "+" else "menos"), [a, (a[0] + 5, a[1], a[2]), (b[0] + 5, b[1], b[2]), b], 1.1, "vermelho" if s == "+" else "preto", 2.6,
         "Perna do condensador, com manga", "condensador (%s)" % s.replace("-", "−"), "WAGO " + t)
for s, n, k in (("+", 4, 0), ("-", 6, 1)):
    a, b = P("wago_5V", s + ("1" if s == "+" else "3")), P("alimentacao_do_Pi", "p%d" % n)
    x, y = 334.6 + 2.8 * k, 2.4
    Cabo("5V_pino%d" % n, [a, (x, a[1], a[2]), (x, a[1] + 6, CZ0 + 33), (x, y, CZ0 + 33), (b[0], y, ZP + 13.5), (b[0], b[1], ZP + 13.5), b], D075, "branco", 4.4,
         "Alimentação do Pi, " + ("+5 V" if s == "+" else "GND"), "WAGO " + ("+5 V" if s == "+" else "GND"), "pino %d do Raspberry Pi" % n, S075)
a, b = P("interruptor_eletronica", "2"), P("divisores_de_tensao", "bat")
Cabo("leitura_2200", [(a[0] - 1.6, a[1] + 1.2, a[2] - 1.5), (a[0] - 1.6, a[1] + 1.2, a[2] - 7), (b[0], b[1], a[2] - 7), (b[0], b[1], b[2] + 7), b], D022, "vermelho", 4,
     "Leitura da bateria de 2200", "positivo depois do interruptor", "resistência de 10 kΩ e entrada A2 do ADC", S022)

# ---- sensores, GPS, rádio e USB
for k, (n, t, cor) in enumerate(((9, "GND", "preto"), (5, "relógio (SCL)", "amarelo"), (3, "dados (SDA)", "azul"), (1, "3,3 V", "vermelho"))):
    a, b = P("fichas_GPIO", "p%d" % n), P("ligador_sensores", "%d" % (k + 1))
    z, y = CZ0 + 61.5, 4.6 + 1.6 * k
    x = a[0] + (2.6 if n == 9 else 0)              # o do pino 9 desvia-se do fio do pino 10
    Cabo("i2c_%d" % (k + 1), [a, (a[0], a[1], z), (x, a[1] + 4.2, z), (x, y, z), (b[0], y, z), (b[0], b[1], z), b] if n == 9 else
         [a, (a[0], a[1], z), (a[0], y, z), (b[0], y, z), (b[0], b[1], z), b], D022, cor, 2.6, "Sensores (I²C), " + t,
         "pino %d do Raspberry Pi" % n, "placa de ligações, para o ADC e o BNO055", S022)
    a, b = P("ligador_bno", "%d" % (k + 1)), P("bno055", "p%d" % (k + 1))
    Cabo("bno055_%d" % (k + 1), [a, (a[0], a[1], b[2] + 5), (b[0], b[1] + 2, b[2] + 5), (b[0], b[1], b[2] + 3.5), b], D022, cor, 3, "BNO055, " + t, "placa de ligações", "BNO055", S022)
for k, (n, porta, t, cor) in enumerate(((20, "GND", "GND", "roxo"), (10, "TX", "TX do GPS para RX do Pi", "azul"), (8, "RX", "RX do GPS para TX do Pi", "verde"), (17, "VCC", "3,3 V", "amarelo"))):
    a, b = P("gps_neo8m", porta), P("fichas_GPIO", "p%d" % n)
    x, y, z = 299.5 - 1.6 * k, -3.1 + 1.6 * k, CZ0 + 67.5 + 1.6 * k
    Cabo("gps_%d" % (k + 1), [a, (x, a[1], a[2]), (x, y, z), (b[0], y, z), (b[0], b[1], z), b], D022, cor, 4, "GPS, " + t, "GPS", "pino %d do Raspberry Pi" % n, S022)
a, b = P("antena_gps", "cabo"), P("gps_neo8m", "antena")
Cabo("cabo_antena_gps", [a, (a[0] - 4.6, a[1], a[2]), (a[0] - 4.6, a[1], b[2] + 5), (b[0], b[1], b[2] + 5), b], 1.3, "cinza", 2.6,
     "Cabo da antena GPS", "antena GPS", "ficha dourada da placa do GPS", "da própria antena")
for k, (n, t, cor) in enumerate((("corte BB", "corte de bombordo", "azul"), ("corte EB", "corte de estibordo", "verde"), ("GND", "GND", "preto"))):
    a, b = P("radio_LoRa32_868", n), P("ligador_radio", "%d" % (k + 1))
    Cabo("radio_%d" % (k + 1), [a, (a[0], a[1], a[2] + 5.5), (b[0], b[1], a[2] + 5.5), b], D022, cor, 3.4,
         "Placa de rádio, " + t, "placa de rádio", "placa de ligações", S022)
a, b = P("usb_esp32", "cabo"), P("usb_pi_esp32", "cabo")
Cabo("cabo_USB_esp32", [a, (310.6, a[1], a[2]), (310.6, a[1], CZ0 + 45.8), (436, a[1], CZ0 + 45.8), (436, b[1], b[2]), b], 3.6, "borracha", 7,
     "Cabo USB-A para USB-C", "Raspberry Pi (USB 3)", "ESP32 dos motores")
a, b = P("usb_radio", "cabo"), P("usb_pi_radio", "cabo")
Cabo("cabo_USB_radio", [a, (437, a[1], a[2]), (437, b[1], b[2]), b], 3.6, "borracha", 10,
     "Cabo USB-A para micro-USB", "Raspberry Pi (USB 2)", "placa de rádio LoRa")
a, b = P("rabicho_SMA", "cabo"), P("antena_passagem_SMA", "cabo")
Cabo("cabo_da_antena", [a, (292, a[1], a[2]), (292, 7, a[2] + 3), (414, 7, a[2] + 3), (420, b[1], b[2] + 8), (426, b[1], b[2]), b], 2.6, "borracha", 6,
     "Extensão da antena, SMA", "placa de rádio LoRa", "passagem SMA na parede de trás")


# ================================================================ cascos ===
# caixa -> TR4 -> travessa oca -> TR5 e P3 -> canal na espuma -> cavidade do motor
BY, BZ = BUCINS[1][0], CZ0 + BUCINS[1][1]
CAMINHO_SINAIS = [(424, BY, BZ), (485, BY, BZ), (485, 84, BZ), (485, 84, 130), (505, 86, 130), (592, 94, 130), (612, 97.4, 133), (624.5, 97.4, 133)]
FIOS = (("amarelo", "sinal do ESC"), ("preto", "GND do ESC"), ("azul", "ordem de corte"), ("branco", "GND da ordem de corte"),
        ("vermelho", "tensão da bateria"), ("verde", "reserva"))


# lugar de cada fio à saída da manga, para se abrirem sem se cruzarem (graus; na caixa 0 = estibordo, no casco 0 = para fora)
RODA_CAIXA, RODA_CASCO = (270, 210, 150, 330, 90, 30), (90, 30, 330, 270, 150, 210)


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
    c = K("chave_base", "Base da chave de corte (impressa em 3D)", "Tapa o rasgo do convés e segura a tomada amarela.")
    c.solido("base", im.base_chave().translate((CHAVE_X, CHAVE_Y, 146)), "laranja")
    for y in (-18, 18):
        parafuso(c, (CHAVE_X, CHAVE_Y + y, 149))
    c = K("chave_tomada", "Tomada da chave de corte (XT90-S fêmea)", "Os dois fios são positivos. Sem a chave, o motor e o relé ficam sem energia.", o=(CHAVE_X, CHAVE_Y, 158), x=(0, 0, 1), z=(-1, 0, 0))
    ficha_xt(c, XT90, macho=False, cores=("vermelho", "vermelho"), verde=True)
    c = K("chave_de_corte", "Chave de corte (loop key)", "Puxar tira a energia ao motor deste casco. Tirar sempre antes de mexer nos jatos.", o=(CHAVE_X, CHAVE_Y, 158), x=(0, 0, 1), z=(-1, 0, 0))
    ficha_xt(c, XT90, femea=False, cores=("vermelho", "vermelho"))
    a, b = Q("chave_de_corte", "m-"), Q("chave_de_corte", "m+")
    x, ym, z = a[0], (a[1] + b[1]) / 2, a[2]
    arco = [(15, 24), (17.5, 40), (15.5, 60)]          # a chave que já tens: arco de 35 por 75 mm, cabo solar de 6 mm
    F("arco_da_chave", [a, (x, a[1], z + 6)] + [(x, ym - d, z + h) for d, h in arco] + [(x, ym, z + 76)] + [(x, ym + d, z + h) for d, h in arco[::-1]] + [(x, b[1], z + 6), b],
      6, "vermelho", 13, "Arco da chave de corte", "contacto 1", "contacto 2", "cabo solar de 6 mm")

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
    c = K("ESC_40A", "ESC de 40 A do motor (ZTW Shark G2)", "Transforma a corrente da bateria nas três fases do motor. " + (
        "Aqui monta-se com a etiqueta virada para a chapa, para o + ficar em cima como a estibordo." if e else "É arrefecido com a água que vem do jato."),
          o=(684, 93.5, 93), z=(0, 1, 0))
    esc_40a(c, etiqueta=not e)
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
    F("potencia_4", [a, (752, a[1], a[2]), (770, 115, 101), (770, 115, b[2]), (770, b[1], b[2]), b], D6, "vermelho", 8, "Positivo do motor, já cortado", "relé, terminal 87", "ESC (+)", S6)
    a, b = Q("ficha_XT90_bateria", "m-"), Q("ESC_40A", "-")
    F("potencia_menos", [a, (398, a[1], a[2]), (420, 132.5, 120.5), (752, 132.5, 120.5), (770, 127, 112), (770, 127, b[2]), (770, b[1], b[2]), b],
      D6, "preto", 11, "Negativo do motor", "ficha XT90", "ESC (−)", S6)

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
        F("fase_%s1" % n, [a, (x, a[1], a[2])] + ([(x, y, 62)] if n == "A" else []) + [(x, y, z), (694, y, z)], 3.6, cor, 9, "Fase %s do motor" % n, "ESC", "ficha de bala", "do próprio ESC")
        F("fase_%s2" % n, [(716.5, y, z), (728, y, z), (752, motor[k][1], motor[k][2]), motor[k]], 3.2, cor, 12, "Fase %s do motor" % n, "ficha de bala", "motor", "do próprio motor")

    # ---- sinal do ESC: a ficha que já vem no ESC
    for k, (n, cor, t) in enumerate((("s", "branco", "sinal"), ("5v", "vermelho", "5 V, isolado e sem uso"), ("g", "preto", "GND"))):
        a, b, d = Q("ESC_40A", "sinal"), Q("ficha_ESC", n), 1.4 * (k - 1)
        F("sinal_ESC_%d" % (k + 1), [(a[0], a[1], a[2] - d), (a[0], 107.4 + d, a[2] - d), (a[0], 107.4 + d, b[2]), (736, b[1], b[2]), b], D022, cor, 5, "Ficha do ESC, " + t, "ESC", "ficha de sinal", "do próprio ESC")

    # ---- água, pelo caminho da bancada: jato -> ESC (lado da bateria) -> ESC (lado do motor) -> camisa -> fora
    b1, b2 = Q("ESC_40A", "água bateria"), Q("ESC_40A", "água motor")
    F("agua_1", [(876, 117, 38), (876, 117, 62), (856, 97.5, 70), (786, 97.5, 70), (776, b1[1], b1[2]), b1], 5, "tubo", 9, "Tubo de água", "jato, por fora", "ESC, bico do lado da bateria", "Ø5")
    F("agua_2", [b2, (650, b2[1], b2[2]), (650, 96, 51.5), (781.4, 96.4, 51.5), (781.4, 98, 28.5)], 5, "tubo", 13, "Tubo de água", "ESC, bico do lado do motor", "camisa do motor, bico de entrada", "Ø5")
    F("agua_3", [(786.5, 117, 41.6), (766, 117, 41.6), (766, 137, 70), (814, 137, 70), (820, 137, 58)], 5, "tubo", 15, "Tubo de água", "camisa do motor, bico Out", "fora do barco", "Ø5")

    # ---- os 6 fios nas duas pontas
    for k, (cor, t) in enumerate(FIOS):
        dy, dz = roda(RODA_CAIXA[k])
        a = P("bornes_%s" % lado, str(k + 1))
        ym = BY * sy                                  # os bornes não são espelhados: o 1 fica sempre a bombordo
        q0, xt = (425.5, ym + dy, BZ + dz), 410.4 + 2.15 * k
        na_caixa = ("ESP32, %s" % gpio, "GND", "placa de rádio, corte de %s" % nome_lado, "GND", "ADC, entrada %s, com 2 kΩ para o GND" % canal, "sem uso")[k]
        no_casco = ("sinal da ficha do ESC", "GND da ficha do ESC", "sinal do módulo do relé", "GND do sinal do módulo", "10 kΩ ligados depois do relé", "sem uso, ponta isolada")[k]
        titulo = "Fio %d, %s: %s" % (k + 1, cor, t)
        curva = [(xt, ym + dy, BZ + dz), (xt, a[1], a[2])] if k else [(412, ym + dy, BZ - 1.7), (409, a[1], a[2] - .3)]
        Cabo("fio%d_caixa_%s" % (k + 1, lado), [q0] + curva + [a], D022, cor, 2.6, titulo, na_caixa, no_casco, S022)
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
    for f, (faz, qtd, titulo, _) in im.IMPRIMIR.items():     # peças a imprimir, já deitadas como saem da impressora
        s = faz()
        b = s.val().BoundingBox()
        cq.exporters.export(s.translate((-b.xmin, -b.ymin, -b.zmin)), os.path.join(OUT, "imprimir", f + ".stl"), tolerance=0.03, angularTolerance=0.15)
        print("%-24s %d × %s  %.0f × %.0f × %.0f mm  válido: %s" % (f, qtd, titulo, b.xlen, b.ylen, b.zlen, s.val().isValid()))
    # corte 2D do acrílico e da junta
    for f, s in (("janela_acrilico_3mm", ACRILICO), ("janela_junta_EPDM_1_5mm", JUNTA)):
        v = s.faces("<Z").val()
        b = v.BoundingBox()
        cq.exporters.export(cq.Workplane("XY").add(v.translate(cq.Vector(-b.xmin, -b.ymin, -b.zmin))), os.path.join(OUT, "imprimir", f + ".dxf"))
    print("escrito", OUT, "-", len(COMPS), "componentes e", len(CABOS), "fios")
