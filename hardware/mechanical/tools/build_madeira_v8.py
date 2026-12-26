#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - modelo de construção em madeira v8 (contraplacado 4 mm; travessas T1/T3 e reforço da popa em 8 mm) (gerado, não editar à mão).

Cada peça da lista de corte é um sólido com nome próprio, dentro de cada
casco ficam os núcleos de XPS e por cima as escotilhas e as travessas.
Contornos iguais aos da lista de corte R9 (2026-12-26); as aberturas da P3, P4,
P5, P8, TR4, TR5 e J4 são lidas de lista_corte_4mm.py. A espuma é só indicativa:
corta-se à mão, à medida dos cabos, ESCs, baterias e motores.

Sistema de coordenadas (mm): X proa->popa, Y bombordo(-)/estibordo(+),
Z quilha->cima. Convés a z = 146.

Uso:  python3 build_madeira_v8.py [saida.step]
Requer: cadquery (pip install cadquery)
"""
import math
import os
import sys
import cadquery as cq

import caixa_ip66 as cx
from lista_corte_4mm import EIXO, PECAS, T_ALT, T_COMP, T_LARG

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "SAILSAFE_madeira_v8.step")

COR = {
    "contraplacado": cq.Color(0.86, 0.72, 0.50),
    "contraplacado_6": cq.Color(0.78, 0.60, 0.38),
    "contraplacado_9": cq.Color(0.70, 0.52, 0.30),
    "xps": cq.Color(0.55, 0.75, 0.95),
    "ripa": cq.Color(0.60, 0.42, 0.22),
    "junta": cq.Color(0.10, 0.10, 0.10),
    "ref": cq.Color(0.65, 0.65, 0.68),
}

asm = cq.Assembly(name="SAILSAFE_madeira_v8")


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def hole_z(solid, x, y, d):
    """furo vertical (eixo Z) que atravessa tudo"""
    return solid.cut(cq.Workplane("XY").circle(d / 2).extrude(1000).translate((x, y, -500)))


ABERTURAS = {p["ref"]: p["abre"] for p in PECAS}


def abrir(solid, ref, plano, ox, oy, trocar=False):
    """faz na peça as aberturas da lista de corte.

    (ox, oy) é o canto inferior esquerdo da peça no plano XY ou YZ do barco;
    trocar=True quando o comprimento da peça corre no segundo eixo do plano.
    """
    for a in ABERTURAS[ref]:
        w, h = (a[3], a[3]) if a[0] == "furo" else a[3:5]
        x, y = a[1:3]
        if trocar:
            x, y, w, h = y, x, h, w
        f = cq.Workplane(plano).center(ox + x, oy + y)
        if a[0] == "furo":
            f = f.circle(w / 2)
        elif a[0] in ("vao", "entalhe"):
            f = f.rect(w, h)
        elif a[0] == "arco":
            topo = cq.Workplane(plano).center(ox + x, oy + h - w / 2).circle(w / 2)
            solid = solid.cut(topo.extrude(1000, both=True))
            f = cq.Workplane(plano).center(ox + x, oy + (h - w / 2) / 2).rect(w, h - w / 2)
        else:
            f = f.slot2D(max(w, h), min(w, h), 0 if w > h else 90)
        solid = solid.cut(f.extrude(1000, both=True))
    return solid


def add(shape, name, cor):
    asm.add(shape, name=name, color=COR[cor])


def mirror(shape):
    return shape.mirror("XZ")


# ------------------------------------------------------------------ cascos --
def casco(lado):
    """constrói um casco a estibordo (Y>0); bombordo é o espelho."""
    m = (lambda s: s) if lado == "EB" else mirror
    p = {}

    # peles da zona plana (X 200..800), contraplacado de 4 mm
    p["P1_pele_lateral_int"] = box(200, 800, 59, 63, 0, 146)
    p["P1_pele_lateral_ext"] = box(200, 800, 171, 175, 0, 146)
    p["P2_pele_fundo"] = box(200, 800, 63, 171, 0, 4)
    p["P3_pele_conves"] = abrir(box(200, 800, 63, 171, 142, 146), "P3", "XY", 200, 63)
    p["P4_pele_popa"] = abrir(box(800, 804, 59, 175, 0, 146), "P4", "YZ", 59, 0)
    p["P5_reforco_popa_8mm"] = abrir(box(792, 800, 63, 171, 4, 142), "P5", "YZ", 63, 4)

    # forro do alojamento da bateria (fundo a z = 80, interior 165 x 62)
    p["P6_fundo_alojamento"] = box(254.5, 427.5, 88, 158, 76, 80)
    p["P7_parede_comprida_a"] = box(254.5, 427.5, 88, 92, 80, 142)
    p["P7_parede_comprida_b"] = box(254.5, 427.5, 154, 158, 80, 142)
    p["P8_parede_curta_a"] = box(254.5, 258.5, 92, 154, 80, 142)
    p["P8_parede_curta_b"] = abrir(box(423.5, 427.5, 92, 154, 80, 142), "P8", "YZ", 92, 80)

    # longarinas de convés (por baixo da pele do convés)
    # 2 camadas de 4 mm; 28 de largo para caber entre os rasgos dos cabos e da chave
    lon_proa = box(200, 245, 101, 129, 134, 142)
    lon_re = box(430, 600, 101, 129, 134, 142)
    p["L2_longarina_proa_8mm"] = lon_proa
    p["L1_longarina_re_8mm"] = lon_re

    # núcleo de XPS da zona plana, com os rebaixos
    xps = box(200, 792, 63, 171, 4, 142)
    xps = xps.cut(box(254.5, 427.5, 88, 158, 76, 142))   # alojamento da bateria
    xps = xps.cut(box(615, 792, 89.5, 144.5, 20, 142))   # cavidade do motor + ESC
    xps = xps.cut(lon_proa).cut(lon_re)
    # dois canais abertos por cima, a fazer à mão antes de colar o convés
    xps = xps.cut(box(473, 615, 74, 100, 118, 142))      # cabo de 6 fios: do furo do convés à cavidade do motor
    xps = xps.cut(box(427.5, 615, 129, 145, 112, 142))   # bateria -> chave de corte -> cavidade do motor
    xps = xps.cut(box(508, 566, 129, 160, 110, 142))     # alargamento por baixo da chave de corte
    xps = xps.cut(box(748, 792, 92, 142, 4, 142))        # motor e camisa: até à pele do fundo
    p["XPS_nucleo"] = xps

    # proa X 0..200: cunha com 4 faces planas, pele de 4 mm por fora
    fora = (cq.Workplane("YZ").workplane(offset=200).center(117, 73).rect(116, 146)
            .workplane(offset=-200).center(0, -4).rect(5, 94).loft())
    # faces interiores = cada face exterior desviada 4 mm para dentro (planos exatos)
    dentro = (cq.Workplane("YZ").workplane(offset=200).center(117, 72.990).rect(107.698, 137.931)
              .workplane(offset=-192).center(0, 69.150 - 72.990).rect(1.138, 88.011).loft())
    p["P12_P13_P14_pele_proa"] = fora.cut(dentro)
    p["XPS_proa"] = dentro

    # escotilhas: aro (P10), junta de neopreno, tampa (P9), reforço (P11)
    for nome, x0, y0 in (("bateria", 248.5, 80.5), ("motor", 600, 74.5)):
        x1, y1 = x0 + 185, y0 + 85
        aro = box(x0, x1, y0, y1, 146, 150).cut(box(x0 + 15, x1 - 15, y0 + 15, y1 - 15, 140, 160))
        junta = box(x0, x1, y0, y1, 150, 153).cut(box(x0 + 15, x1 - 15, y0 + 15, y1 - 15, 140, 160))
        tampa = box(x0, x1, y0, y1, 153, 157)
        for hx in (x0 + 7.5, x0 + 92.5, x0 + 177.5):
            for hy in (y0 + 7.5, y1 - 7.5):
                aro = hole_z(aro, hx, hy, 6)
                junta = hole_z(junta, hx, hy, 4.5)
                tampa = hole_z(tampa, hx, hy, 4.5)
        p["P10_aro_escotilha_" + nome] = aro
        p["junta_neopreno_" + nome] = junta
        p["P9_tampa_escotilha_" + nome] = tampa
        p["P11_reforco_tampa_" + nome] = box(x0 + 16, x1 - 16, y0 + 16, y1 - 16, 157, 161)

    cores = {}
    for k in p:
        if k.startswith("XPS"):
            cores[k] = "xps"
        elif k.startswith(("L1", "L2", "P11")):
            cores[k] = "ripa"
        elif k.startswith("junta"):
            cores[k] = "junta"
        elif k.startswith("P5"):
            cores[k] = "contraplacado_6"
        else:
            cores[k] = "contraplacado"
    for k, s in p.items():
        add(m(s), "casco_%s/%s" % (lado, k), cores[k])


casco("EB")
casco("BB")


# --------------------------------------------------------------- travessas --
def travessa(nome, x0, t, oca):
    x1 = x0 + 45
    z0, z1 = 146, 186
    y = 175 - t
    cor = "contraplacado_6" if t == 8 else "contraplacado"
    face_vante = box(x0, x0 + t, -y, y, z0, z1)
    face_re = box(x1 - t, x1, -y, y, z0, z1)
    baixo = box(x0 + t, x1 - t, -y, y, z0, z0 + t)
    cima = box(x0 + t, x1 - t, -y, y, z1 - t, z1)
    if oca:
        face_vante = abrir(face_vante, "TR4", "YZ", -y, z0)               # para a caixa IP66
        baixo = abrir(baixo, "TR5", "XY", x0 + t, -y, trocar=True)        # de cada casco
    pre = "TR4" if oca else "TR1"
    add(face_vante, "%s/%s_face_vante" % (nome, pre), cor)
    add(face_re, "%s/%s_face_re" % (nome, pre), cor)
    add(baixo, "%s/%s_baixo" % (nome, "TR5" if oca else "TR2"), cor)
    add(cima, "%s/%s_cima" % (nome, "TR5" if oca else "TR2"), cor)
    add(box(x0, x1, -175, -y, z0, z1), "%s/%s_topo_BB" % (nome, "TR6" if oca else "TR3"), cor)
    add(box(x0, x1, y, 175, z0, z1), "%s/%s_topo_EB" % (nome, "TR6" if oca else "TR3"), cor)
    if not oca:
        add(box(x0 + t, x1 - t, -y, y, z0 + t, z1 - t), "%s/XPS_nucleo" % nome, "xps")


travessa("T1", 200, 8, False)
travessa("T2", 462.5, 4, True)
travessa("T3", 545, 8, False)

# ----------------------------------------------- motor, jato e tampa -------
def cil_x(x0, x1, d, y=117, z=EIXO):
    return cq.Workplane("YZ").center(y, z).circle(d / 2).extrude(x1 - x0).translate((x0, 0, 0))


def cone_x(x0, x1, d0, d1, y=117, z=EIXO):
    return cq.Workplane(cq.Solid.makeCone(d0 / 2, d1 / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


def cil_z(x, y, z0, z1, d):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def motor_e_jato():
    """formas tiradas das medidas e das fotografias; só referência."""
    x = 805                                            # ponta do motor, 1 mm para lá da P4
    motor = cil_x(x - 35, x, 24).edges("<X").chamfer(1).edges(">X").chamfer(.8)
    tampa = cil_x(x - 41, x - 35, 22.4).edges("<X").chamfer(1.6).union(cil_x(x - 43, x - 40, 8))       # tampa preta, por onde saem os fios
    # camisa D24-L25: duas abas de 32 com uma cintura no meio, como nas fotografias
    camisa = (cil_x(x - 32, x - 21.5, 32).edges("<X or >X").chamfer(.7).union(cone_x(x - 21.5, x - 20, 32, 28)).union(cil_x(x - 20, x - 15.5, 28))
              .union(cone_x(x - 15.5, x - 14, 28, 32)).union(cil_x(x - 14, x - 5, 32)).cut(cil_x(x - 32, x - 5, 24)))
    # os dois cotovelos de latão. O "Out" (do lado do jato) vira para a frente, como na fotografia; o
    # outro vem virado para o jato e aqui está rodado para cima, senão o tubo batia na P5.
    bicos = (box(x - 16, x - 9.5, 113.75, 120.25, EIXO + 15, EIXO + 23).edges("|Y").chamfer(1)
             .union(cil_x(x - 23, x - 16, 4.4, z=EIXO + 19.6))
             .union(box(x - 26.6, x - 20.6, 95, 102, EIXO - 3, EIXO + 3).edges("|Y").chamfer(1))
             .union(cil_z(x - 23.6, 98, EIXO + 3, EIXO + 10, 4.4)))
    b = EIXO - 17                                      # base do jato
    e = b + 15                                         # eixo do tubo
    chapa = (box(x, x + 3, 102.5, 131.5, b, EIXO).union(cil_x(x, x + 3, 29).intersect(
        box(x, x + 3, 100, 134, EIXO, b + 30))))
    # corpo: base com a entrada de água, conduta em cunha, tubo, anel com parafusos e bico
    alma = box(x + 3, x + 58, 115.5, 118.5, b, b + 28).cut(box(x + 3, x + 24, 110, 124, EIXO - 6, EIXO + 6))
    conduta = (cq.Workplane("XZ").polyline([(x + 20, b), (x + 70, b), (x + 70, EIXO + 5), (x + 58, EIXO + 7),
                                            (x + 50, EIXO)]).close().extrude(23).translate((0, 128.5, 0)).edges("|X").fillet(2))
    nervura = cil_x(x + 1, x + 60, 3.4, z=b + 28.4)    # a nervura comprida por cima
    jato = (chapa.union(alma).union(conduta).union(box(x, x + 72, 102.5, 131.5, b, b + 3).edges(">X and |Z").fillet(5))
            .union(nervura).union(cil_x(x + 24, x + 60, 10)).union(cil_x(x + 50, x + 66, 26, z=e))
            .union(cil_x(x + 60, x + 64, 29.6, z=e)).union(cil_x(x + 65, x + 68.5, 29.6, z=e))
            .union(cil_x(x + 68, x + 82, 24, z=e)).union(cone_x(x + 82, x + 88, 24, 21, z=e))
            .union(cil_x(x + 76, x + 86, 25.4, z=e)).union(cone_x(x + 86, x + 91, 25.4, 20.4, z=e)).union(cil_x(x + 91, x + 103, 20.4, z=e)))
    jato = jato.union(cil_z(x + 80, 117, e + 11, e + 14.4, 4)).union(cil_z(x + 80, 117, e - 14.4, e - 11, 4))        # pinos onde o bico roda
    jato = jato.union(box(x + 76, x + 84, 127, 139, e - 1.4, e + 1.4).union(cil_z(x + 80, 139, e - 1.4, e + 1.4, 8)))   # braço do bico
    jato = jato.union(cil_z(x + 71, 117, b + 26, b + 37.6, 3.6))                                    # saída de água, por confirmar
    jato = jato.cut(cil_x(x + 84, x + 110, 16.4, z=e))
    paraf = cil_z(x + 80, 139, e + 1.4, e + 9, 6.4).cut(cil_z(x + 80, 139, e + 2, e + 12, 2.8))         # barrilete de latão do braço
    for k in range(6):                                 # parafusos do anel
        ang = math.radians(30 + 60 * k)
        paraf = paraf.union(cil_x(x + 68, x + 69.6, 3.4, y=117 + 12.9 * math.cos(ang), z=e + 12.9 * math.sin(ang)))
    for y, z in ((105.6, EIXO + 7), (128.4, EIXO + 7), (105.6, EIXO - 8), (128.4, EIXO - 8)):       # os que prendem à popa
        paraf = paraf.union(cil_x(x + 3, x + 4.6, 5, y=y, z=z))
    return {"motor": motor, "motor_tampa": tampa, "camisa": camisa, "bicos": bicos, "jato": jato, "jato_latao": paraf, "acoplador": cil_x(x + 5, x + 24, 9)}


def tampa_jato():
    x0, x1, y0, y1, z0, z1 = 804, 804 + T_COMP, 117 - T_LARG / 2, 117 + T_LARG / 2, 4, 4 + T_ALT
    # recorte da peça de trás: feito à mão na montagem, aqui só indicativo. É aberto em
    # baixo e nunca estreita para baixo, para a tampa entrar por cima do jato.
    tras = box(x1 - 4, x1, y0, y1, z0, z1)
    for corte in (box(800, 900, 115, 119, 0, 100), box(800, 900, 111, 123, 0, EIXO), cil_x(800, 900, 12),
                  box(800, 900, 104, 130, 0, 14), box(800, 900, y0, y1, 0, 9)):
        tras = tras.cut(corte)
    return {
        "J1_lado_a": box(x0, x1, y0 - 4, y0, z0, z1),
        "J1_lado_b": box(x0, x1, y1, y1 + 4, z0, z1),
        "J2_cima": box(x0, x1, y0 - 4, y1 + 4, z1, z1 + 4),
        "J3_tras": tras,
        "J4_aro": abrir(box(x0, x0 + 4, y0 - 16, y1 + 16, z0, z1 + 16), "J4", "YZ", y0 - 16, z0),
    }


REF = motor_e_jato()
for lado, m in (("EB", lambda s: s), ("BB", mirror)):
    for k, s in tampa_jato().items():
        add(m(s), "tampa_jato_%s/%s" % (lado, k), "contraplacado")
    for k, s in REF.items():
        add(m(s), "referencia/%s_%s" % (k, lado), "ref")

# ------------------------------------------------- apoio da caixa IP66 ------
# C1: 4 por baixo da caixa, em cima do convés, e 4 encostos ao alto, de 2 camadas, entre a caixa e as
# travessas. O que falta para encostar à caixa (cerca de 5 mm) é neopreno. Mais 2 por dentro da T2,
# onde aparafusam as cintas, e 2 de reserva.
n = 0
for x0 in (262, 400):
    for y0 in (59, -79):
        n += 1
        add(box(x0, x0 + 45, y0, y0 + 20, 146, 150), "caixa_IP66_apoio/C1_calco_%d" % n, "ripa")
n = 0
for x0, x1, lado in ((245, 249, 1), (249, 253, 1), (458.5, 462.5, -1), (454.5, 458.5, -1)):
    for y0 in (44, -64):
        n += 1
        add(box(x0, x1, y0, y0 + 20, 146, 191), "caixa_IP66_apoio/C1_encosto_%d" % n, "ripa")
for i, y0 in enumerate((50, -70), 1):
    add(box(474, 494, y0 - 12.5, y0 + 32.5, 178, 182), "T2/C1_reforco_cinta_%d" % i, "ripa")
add(cq.Workplane(cq.Compound.makeCompound([cx.corpo().val(), cx.tampa().val(), cx.fechos().val()])), "referencia/caixa_IP66", "ref")

if __name__ == "__main__":
  asm.save(OUT)
  glb = OUT.rsplit(".", 1)[0] + ".glb"
  asm.save(glb)
  print("escrito", OUT, "e", glb, "-", len(list(asm.traverse())), "nós")
