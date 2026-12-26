#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - câmara, rádio e corte à distância v1 (gerado, não editar à mão).

Janela da câmara na face de vante da caixa IP66, antena LoRa no costado da
caixa, um relé por casco, e os 3 bucins com um cabo de 6 fios para cada casco.
Serve para ver onde cabe e para imprimir as duas peças da janela. As placas são
envolventes simplificadas e os cabos são indicativos.

Sistema de coordenadas igual ao build_madeira_v8.py (mm): X proa->popa,
Y bombordo(-)/estibordo(+), Z quilha->cima. Convés a z = 146.
Posições dentro da caixa: as do build_concept_v6_4.py.

Uso:  python3 build_eletronica_v1.py [pasta_de_saida]
Requer: cadquery (pip install cadquery)
"""
import math
import os
import sys
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "eletronica_v1"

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

COR = {
    "caixa": cq.Color(0.65, 0.65, 0.68, 0.35), "laranja": cq.Color(0.95, 0.47, 0.17),
    "acrilico": cq.Color(0.62, 0.83, 0.92, 0.45), "borracha": cq.Color(0.10, 0.10, 0.11),
    "pcb": cq.Color(0.11, 0.42, 0.23), "pcb_azul": cq.Color(0.10, 0.25, 0.56),
    "pcb_roxo": cq.Color(0.36, 0.18, 0.56), "preto": cq.Color(0.16, 0.18, 0.20),
    "metal": cq.Color(0.79, 0.81, 0.83), "amarelo": cq.Color(0.90, 0.80, 0.20),
    "vermelho": cq.Color(0.80, 0.15, 0.15), "cinza": cq.Color(0.60, 0.60, 0.62),
    "cabo": cq.Color(0.80, 0.82, 0.84), "branco": cq.Color(0.96, 0.96, 0.94),
    "castanho": cq.Color(0.72, 0.52, 0.30), "azul": cq.Color(0.10, 0.40, 0.85), "verde": cq.Color(0.10, 0.60, 0.25),
}
pecas = {}


def add(nome, s, cor):
    pecas[nome] = (s, cor)


def dentro(nome, s, cor):
    """peça dentro da caixa: cotas do v6.4, que tinha o fundo da caixa a z = 152"""
    add(nome, s.translate((0, 0, CZ0 - 152)), cor)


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
ext = cq.Workplane("XY").box(CX1 - CX0, 2 * CY, CZ1 - CZ0, centered=False).translate((CX0, -CY, CZ0)).edges("|Z").fillet(5)
inte = cq.Workplane("XY").box(CX1 - CX0 - 2 * PAREDE, 2 * (CY - PAREDE), CZ1 - CZ0 - 2 * PAREDE, centered=False).translate(
    (CX0 + PAREDE, -CY + PAREDE, CZ0 + PAREDE)).edges("|Z").fillet(3)
casca = ext.cut(inte)
casca = casca.cut(plano(-PAREDE - 1).circle(D_FURO / 2).extrude(PAREDE + 2))
casca = casca.cut(plano(-PAREDE - 1).pushPoints(CANTOS).circle(1.6).extrude(PAREDE + 2))
sma = cq.Workplane(cq.Plane(origin=(ANT_X, CY - PAREDE - 1, ANT_Z), xDir=(1, 0, 0), normal=(0, 1, 0)))
casca = casca.cut(sma.circle(D_SMA / 2).extrude(PAREDE + 2))
tras = cq.Workplane(cq.Plane(origin=(CX1 - PAREDE - 1, 0, BUC_Z), xDir=(0, 1, 0), normal=(1, 0, 0)))
casca = casca.cut(tras.pushPoints([(y, 0) for y in BUC_Y]).circle(D_BUC / 2).extrude(PAREDE + 2))
corte = box(0, -200, Z_JUNTA, 900, 400, 200)
add("caixa_IP66_corpo", casca.cut(corte), "caixa")
add("caixa_IP66_tampa", casca.intersect(corte), "caixa")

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
add("janela_junta_EPDM", junta, "borracha")
add("janela_acrilico_3mm", acr, "acrilico")
add("janela_aro_exterior", aro, "laranja")
add("janela_suporte_camara", sup, "laranja")

u_cab = u_aro + E_ARO
anil = plano(u_cab).pushPoints(CANTOS).circle(4.5).circle(1.6).extrude(1.2)
par = (plano(u_cab + 1.2).pushPoints(CANTOS).circle(2.85).extrude(1.9)
       .union(plano(u_cab + 1.2 - 20).pushPoints(CANTOS).circle(1.5).extrude(20.5))
       .union(plano(u_sup - 2.4).pushPoints(CANTOS).polygon(6, 6.35).extrude(2.4)))
add("janela_anilhas_vedantes", anil, "borracha")
add("janela_parafusos_M3x20", par, "metal")

# Camera Module 3: placa 25 x 23,862, furos a 2 mm dos bordos
cam = (plano(u_placa - 1.1).center(0, 14.4 - 23.862 / 2).rect(25, 23.862).extrude(1.1)
       .cut(plano(u_placa - 2).pushPoints(FUROS_CAM).circle(1.1).extrude(4)))
add("camara_placa", cam, "pcb")
add("camara_sensor", plano(u_placa).rect(10.8, 10.8).extrude(5.8)
    .union(plano(u_placa + 5).circle(3.475).extrude(LENTE_H - 5)), "preto")
add("camara_conector", plano(u_placa - 1.1 - 2.7).center(0, -6.4).rect(20, 5.5).extrude(2.7), "metal")

# ------------------------------------------- eletrónica (posições do v6.4) --
dentro("bateria_eletronica_3S_2200", box(257.5, -52.5, 155, 35, 105, 25), "amarelo")
pi = (box(300, -72, 163, 85, 56, 1.4).union(box(307, -22.5, 164.4, 51, 5.1, 8.5))
      .union(box(369.7, -70, 164.4, 17.3, 31.7, 15.6)).union(box(365.7, -34, 164.4, 21.3, 16, 13.5))
      .union(box(345, -55, 164.4, 3, 22, 5.5)))
dentro("raspberry_pi_4", pi, "pcb")
dentro("esp32_motores", box(300, 5, 163, 55, 28, 1.6).union(box(312, 11, 164.6, 18, 16, 3.1)), "pcb_azul")
dentro("bno055", box(400, -13.5, 215, 20, 27, 1.6).union(box(403, -7, 155, 14, 14, 60)), "pcb_roxo")
dentro("gps_neo8m", box(260, 47, 240, 25, 25, 1.6).union(box(263.5, 50.5, 241.6, 18, 18, 4))
    .union(box(262, 55, 155, 15, 14, 85)), "pcb_azul")
dentro("conversor_5V", box(300, 38, 155, 65, 35, 20), "cinza")
dentro("condensador_5V", cq.Workplane("YZ").circle(5).extrude(20).translate((362, -5, 160)), "preto")
# fusível em linha no positivo da 2200; não há distribuidor de fusíveis
dentro("fusivel_eletronica_em_linha", box(372, 52, 155, 40, 14, 12), "vermelho")
dentro("ads1015", box(392, 14, 155, 25, 18, 4), "pcb_azul")

# ------------------------------------------------------- bucins e cabos ----
# Montados ao contrário: corpo e aperto por dentro, só a contraporca por fora,
# porque entre a caixa e a T2 há 6,5 mm. O do meio é reserva e fica tapado.
for y, nome in zip(BUC_Y, ("cabo_BB", "reserva", "cabo_EB")):
    f = cq.Workplane(cq.Plane(origin=(CX1 - PAREDE - E_ORING, y, BUC_Z), xDir=(0, 1, 0), normal=(1, 0, 0)))
    b = (f.polygon(6, 21.9).circle(4.2).extrude(-6)
         .union(f.workplane(offset=-20).circle(9.5).circle(4.2).extrude(14))
         .union(f.circle(7.4).circle(4.2).extrude(ROSCA)))
    if nome == "reserva":
        b = b.union(f.workplane(offset=-22).circle(4.2).extrude(12))
    add("bucim_PG9_%s" % nome, b, "preto")
    add("bucim_PG9_%s_oring" % nome, f.circle(9.3).circle(7.4).extrude(E_ORING), "borracha")
    add("bucim_PG9_%s_porca" % nome, f.workplane(offset=E_ORING + PAREDE).polygon(6, 21).circle(7.4).extrude(4.5), "cinza")


def esp(s, sy):
    return s if sy > 0 else s.mirror("XZ")


def cabo(pontos, d):
    c = None
    for a, b in zip(pontos, pontos[1:]):
        v = cq.Vector(*b) - cq.Vector(*a)
        t = cq.Workplane(cq.Plane(origin=a, normal=v.toTuple())).circle(d / 2).extrude(v.Length)
        t = t.union(cq.Workplane("XY").sphere(d / 2).translate(b))
        c = t if c is None else c.union(t)
    return c


# caixa -> TR4 -> travessa oca -> TR5 e P3 -> canal na espuma -> cavidade do motor
CAMINHO_SINAIS = [(424, 30, BUC_Z), (474, 30, BUC_Z), (485, 41, BUC_Z), (485, 74, BUC_Z), (485, 85, BUC_Z - 11),
                  (485, 85, 141), (495, 86, 131), (596, 94, 131), (612, 95, 131)]

# Os 6 fios que saem das pontas do cabo. Cores do desenho; o cabo real pode ter outras.
FIOS = ("amarelo", "preto", "azul", "branco", "vermelho", "verde")


def fio(pontos, d=1.4):
    """fio que passa pelos pontos numa curva suave"""
    p = [cq.Vector(*q) for q in pontos]
    e = cq.Edge.makeSpline(p)
    return cq.Workplane(cq.Plane(origin=p[0], normal=e.tangentAt(0))).circle(d / 2).sweep(cq.Workplane(cq.Wire.assembleEdges([e])))


def roda(k, r=1.42):
    """posição do fio k dentro do cabo: 6 em roda, à volta do meio"""
    a = math.radians(60 * k + 30)
    return r * math.cos(a), r * math.sin(a)


dentro("borne_GND", box(374, 36, 155, 16, 12, 10), "verde")

# --------------------------------------------------- placa de rádio + LoRa --
# Placa só para rádio e corte, separada do Pi e do ESP32 dos motores.
dentro("radio_LoRa32_868", box(335, 67.0, 196, 66, 1.6, 27).union(box(340, 60, 199, 28, 7, 20)), "pcb_azul")
ant = (sma.circle(D_SMA / 2 - .15).extrude(PAREDE + 1 + 12)
       .union(cq.Workplane(cq.Plane(origin=(ANT_X, CY, ANT_Z), xDir=(1, 0, 0), normal=(0, 1, 0))).polygon(6, 9.2).extrude(2.5)))
add("antena_passagem_SMA", ant, "metal")
haste = (box(ANT_X - 5, CY + 9, ANT_Z - 6, 10, 11, 12)
         .union(cq.Workplane("XY").circle(6.45).extrude(183).translate((ANT_X, CY + 14.5, ANT_Z + 6))))
add("antena_LoRa_868", haste, "preto")

# ----------------------------------------------- corte à distância (cascos) --
# Alto e à frente do ESC: o circuito de arrefecimento passa por baixo (OPEN-015).
for lado, sy in (("EB", 1), ("BB", -1)):
    yc = 117 * sy
    rele = box(630, yc - 14, 108, 28, 28, 25)
    for dx, dy, w in ((4, -9, 9.5), (15, -9, 9.5), (4, 8, 6.3), (17, 8, 6.3)):   # linguetas para baixo
        rele = rele.union(box(630 + dx, yc + dy, 97, w, 1.2, 11))
    add("rele_80A_%s" % lado, rele, "preto")
    add("modulo_MOSFET_opto_%s" % lado, box(661, yc - 9, 112, 30, 18, 12), "pcb")
    add("ESC_40A_%s" % lado, box(695, yc - 20, 104, 80, 40, 30), "cinza")
    add("cabo_6_fios_%s" % lado, esp(cabo(CAMINHO_SINAIS, 5.5), sy), "cabo")
    # ponta do cabo dentro da caixa
    passo = [] if sy > 0 else [(400, -15, 165), (393, 4, 164)]
    alvo = [(352, 31 - 3 * (sy < 0), 162), (379, 40 + 3 * (sy < 0), 162.5), (396, 66, 197 + 3 * (sy < 0)),
            (385, 40 + 3 * (sy < 0), 162.5), (404, 24 - 4 * (sy < 0), 156.5), (408, 36 if sy > 0 else -36, 172)]
    for k, (x, y, z) in enumerate(alvo):
        dy, dz = roda(k)
        q0 = (425, 30 * sy + dy, BUC_Z + dz)
        q1 = (418, 30 * sy + 2.2 * dy, BUC_Z + 2.2 * dz)
        if k == 5:
            pts = [q0, q1, (x, y, z)]
        else:
            pts = [q0, q1] + [(a + dy, b + dz, c + dz) for a, b, c in passo] + [((x + (418 if sy > 0 else 393)) / 2, y * .8 + 3, z + 9 if z < 180 else z - 12), (x, y, z)]
        add("fio%d_caixa_%s" % (k + 1, lado), fio(pts), FIOS[k])
    # ponta do cabo no casco: ficha do ESC, bornes do módulo, resistência de 10k e reserva
    casco = [[(640, 96, 132), (662, 95.5, 129), (676, 95.5, 127.5)],
             [(640, 97.5, 131), (662, 98, 129), (676, 98, 127.5)],
             [(630, 99, 135.5), (648, 107, 138), (659.5, 110.5, 135), (661.5, 111, 129)],
             [(628, 101, 135.5), (646, 112, 138), (659.5, 114.5, 135), (661.5, 115, 129)],
             [(622, 95, 122), (632, 96.5, 111), (640, 97, 110)],
             [(618, 92.5, 134), (624, 91.5, 136)]]
    for k, resto in enumerate(casco):
        dy, dz = roda(k)
        add("fio%d_casco_%s" % (k + 1, lado), esp(fio([(611, 95 + dy, 131 + dz)] + resto), sy), FIOS[k])
    add("ficha_ESC_%s" % lado, esp(box(676, 94, 126, 12, 8, 3), sy), "preto")
    for k, c in enumerate(("amarelo", "preto")):
        add("ficha_ESC_fio%d_%s" % (k + 1, lado), esp(fio([(688, 95.5 + 2.5 * k, 127.5), (692, 97 + 2 * k, 124), (695, 99 + 2 * k, 120)]), sy), c)
    add("borne_modulo_%s" % lado, esp(box(661, 109, 124, 8, 8, 8), sy), "verde")
    res = cq.Workplane("YZ").circle(1.3).extrude(7).translate((640, 97, 110))
    add("resistencia_10k_%s" % lado, esp(res.union(fio([(647, 97, 110), (651, 101, 107), (650, 107.9, 102)], .7)), sy), "castanho")
    # bateria do motor e o seu fusível, no alojamento (interior X 258,5..423,5, |Y| 92..154)
    add("LiPo_3S_5000_%s" % lado, esp(box(263.5, 99, 80, 155, 48, 35), sy), "amarelo")
    add("fusivel_propulsao_%s" % lado, esp(box(372, 129, 117, 40, 14, 14), sy), "vermelho")
    for y, cor, n in ((133, "vermelho", "mais"), (139.5, "preto", "menos")):
        add("cabo_propulsao_%s_%s" % (n, lado), esp(cabo([(412, y, 118.5), (624, y, 118.5)], 5.5), sy), cor)

if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "imprimir"), exist_ok=True)
    asm = cq.Assembly(name="SAILSAFE_eletronica_v1")
    for n, (s, c) in pecas.items():
        asm.add(s, name=n, color=COR[c])
    asm.save(os.path.join(OUT, "SAILSAFE_eletronica_v1.step"))
    asm.save(os.path.join(OUT, "SAILSAFE_eletronica_v1.glb"))
    # peças a imprimir, deitadas com a face lisa na mesa
    for nome, ang, f in (("janela_aro_exterior", -90, "janela_aro_exterior"),
                         ("janela_suporte_camara", 90, "janela_suporte_camara")):
        s = pecas[nome][0].rotate((0, 0, 0), (0, 1, 0), -ang)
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
    print("escrito", OUT, "-", len(pecas), "peças")
