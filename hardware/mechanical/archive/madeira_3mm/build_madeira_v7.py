#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - modelo de construção em madeira v7 (gerado, não editar à mão).

Cada peça da lista de corte é um sólido com nome próprio, dentro de cada
casco ficam os núcleos de XPS e por cima as escotilhas e as travessas.
Cotas iguais às do documento «Plano de corte» de 2026-12-08.

Sistema de coordenadas (mm): X proa->popa, Y bombordo(-)/estibordo(+),
Z quilha->cima. Convés a z = 146.

Uso:  python3 build_madeira_v7.py [saida.step]
Requer: cadquery (pip install cadquery)
"""
import sys
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "SAILSAFE_madeira_v7.step"

COR = {
    "contraplacado": cq.Color(0.86, 0.72, 0.50),
    "contraplacado_6": cq.Color(0.78, 0.60, 0.38),
    "contraplacado_9": cq.Color(0.70, 0.52, 0.30),
    "xps": cq.Color(0.55, 0.75, 0.95),
    "ripa": cq.Color(0.60, 0.42, 0.22),
    "junta": cq.Color(0.10, 0.10, 0.10),
    "ref": cq.Color(0.65, 0.65, 0.68),
}

asm = cq.Assembly(name="SAILSAFE_madeira_v7")


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def hole_z(solid, x, y, d):
    """furo vertical (eixo Z) que atravessa tudo"""
    return solid.cut(cq.Workplane("XY").circle(d / 2).extrude(1000).translate((x, y, -500)))


def hole_x(solid, y, z, d):
    """furo segundo X que atravessa tudo"""
    return solid.cut(cq.Workplane("YZ").circle(d / 2).extrude(2000).translate((-1000, y, z)))


def add(shape, name, cor):
    asm.add(shape, name=name, color=COR[cor])


def mirror(shape):
    return shape.mirror("XZ")


# ------------------------------------------------------------------ cascos --
def casco(lado):
    """constrói um casco a estibordo (Y>0); bombordo é o espelho."""
    m = (lambda s: s) if lado == "EB" else mirror
    p = {}

    # peles da zona plana (X 200..800)
    p["P1_pele_lateral_int"] = box(200, 800, 59, 62, 0, 146)
    p["P1_pele_lateral_ext"] = box(200, 800, 172, 175, 0, 146)
    p["P2_pele_fundo"] = box(200, 800, 62, 172, 0, 3)
    conves = box(200, 800, 62, 172, 143, 146)
    conves = conves.cut(box(263.5, 418.5, 95.5, 150.5, 140, 150))   # abertura bateria
    conves = conves.cut(box(615, 770, 89.5, 144.5, 140, 150))       # abertura motor + ESC
    conves = hole_z(conves, 485, 85, 12)                              # cabos, por baixo da T2
    p["P3_pele_conves"] = conves
    p["P4_pele_popa"] = hole_x(box(800, 803, 59, 175, 0, 146), 117, 40, 24)
    p["P5_reforco_popa_9mm"] = hole_x(box(791, 800, 62, 172, 3, 143), 117, 40, 24)

    # forro do alojamento da bateria (fundo a z = 80)
    p["P6_fundo_alojamento"] = box(255.5, 426.5, 89, 157, 77, 80)
    p["P7_parede_comprida_a"] = box(255.5, 426.5, 89, 92, 80, 143)
    p["P7_parede_comprida_b"] = box(255.5, 426.5, 154, 157, 80, 143)
    p["P8_parede_curta_a"] = box(255.5, 258.5, 92, 154, 80, 143)
    p["P8_parede_curta_b"] = box(423.5, 426.5, 92, 154, 80, 143)

    # longarinas de convés (por baixo da pele do convés)
    lon_proa = box(200, 245, 107, 127, 133, 143)
    lon_re = box(430, 600, 107, 127, 133, 143)
    p["longarina_proa"] = lon_proa
    p["longarina_re"] = lon_re

    # núcleo de XPS da zona plana, com os rebaixos
    xps = box(200, 791, 62, 172, 3, 143)
    xps = xps.cut(box(255.5, 426.5, 89, 157, 77, 143))   # alojamento da bateria
    xps = xps.cut(box(615, 791, 89.5, 144.5, 20, 143))   # cavidade do motor + ESC
    xps = xps.cut(lon_proa).cut(lon_re)
    xps = hole_z(xps, 485, 85, 12)                       # passagem dos cabos
    p["XPS_nucleo"] = xps

    # proa X 0..200: cunha com 4 faces planas, pele de 3 mm por fora
    fora = (cq.Workplane("YZ").workplane(offset=200).center(117, 73).rect(116, 146)
            .workplane(offset=-200).center(0, -4).rect(5, 94).loft())
    # faces interiores = cada face exterior desviada 3 mm para dentro (planos exatos)
    dentro = (cq.Workplane("YZ").workplane(offset=200).center(117, 72.994).rect(109.774, 139.952)
              .workplane(offset=-196).center(0, 69.075 - 72.994).rect(0.994, 88.99).loft())
    pele_proa = fora.cut(dentro)
    xps_proa = dentro
    p["P12_P13_P14_pele_proa"] = pele_proa
    p["XPS_proa"] = xps_proa

    # escotilhas: aro (P10), junta de neopreno, tampa (P9), moldura 8x8
    for nome, x0, y0 in (("bateria", 248.5, 80.5), ("motor", 600, 74.5)):
        x1, y1 = x0 + 185, y0 + 85
        aro = box(x0, x1, y0, y1, 146, 149).cut(box(x0 + 15, x1 - 15, y0 + 15, y1 - 15, 140, 160))
        junta = box(x0, x1, y0, y1, 149, 152).cut(box(x0 + 15, x1 - 15, y0 + 15, y1 - 15, 140, 160))
        tampa = box(x0, x1, y0, y1, 152, 155)
        for hx in (x0 + 7.5, x0 + 92.5, x0 + 177.5):
            for hy in (y0 + 7.5, y1 - 7.5):
                aro = hole_z(aro, hx, hy, 6)
                junta = hole_z(junta, hx, hy, 4.5)
                tampa = hole_z(tampa, hx, hy, 4.5)
        mold = box(x0 + 16, x1 - 16, y0 + 16, y1 - 16, 155, 163).cut(
            box(x0 + 24, x1 - 24, y0 + 24, y1 - 24, 150, 170))
        p["P10_aro_escotilha_" + nome] = aro
        p["junta_neopreno_" + nome] = junta
        p["P9_tampa_escotilha_" + nome] = tampa
        p["moldura_8x8_" + nome] = mold

    cores = {}
    for k in p:
        if k.startswith("XPS"):
            cores[k] = "xps"
        elif k.startswith(("longarina", "moldura")):
            cores[k] = "ripa"
        elif k.startswith("junta"):
            cores[k] = "junta"
        elif k.startswith("P5"):
            cores[k] = "contraplacado_9"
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
    cor = "contraplacado_6" if t == 6 else "contraplacado"
    face_vante = box(x0, x0 + t, -y, y, z0, z1)
    face_re = box(x1 - t, x1, -y, y, z0, z1)
    baixo = box(x0 + t, x1 - t, -y, y, z0, z0 + t)
    cima = box(x0 + t, x1 - t, -y, y, z1 - t, z1)
    if oca:
        face_vante = hole_x(face_vante, 0, 166, 20)      # saída para a caixa IP66
        for yy in (85, -85):
            baixo = hole_z(baixo, (x0 + x1) / 2, yy, 12)  # entrada dos cabos de cada casco
    pre = "TR4" if oca else "TR1"
    add(face_vante, "%s/%s_face_vante" % (nome, pre), cor)
    add(face_re, "%s/%s_face_re" % (nome, pre), cor)
    add(baixo, "%s/%s_baixo" % (nome, "TR5" if oca else "TR2"), cor)
    add(cima, "%s/%s_cima" % (nome, "TR5" if oca else "TR2"), cor)
    add(box(x0, x1, -175, -y, z0, z1), "%s/%s_topo_BB" % (nome, "TR6" if oca else "TR3"), cor)
    add(box(x0, x1, y, 175, z0, z1), "%s/%s_topo_EB" % (nome, "TR6" if oca else "TR3"), cor)
    if not oca:
        add(box(x0 + t, x1 - t, -y, y, z0 + t, z1 - t), "%s/XPS_nucleo" % nome, "xps")


travessa("T1", 200, 6, False)
travessa("T2", 462.5, 3, True)
travessa("T3", 545, 6, False)

# ------------------------------------------------- apoio da caixa IP66 ------
for i, (x0, y0) in enumerate(((250, 58), (250, -78), (434, 58), (434, -78)), 1):
    add(box(x0, x0 + 24, y0, y0 + 20, 146, 152), "caixa_IP66_apoio/calco_%d" % i, "ripa")
add(box(252, 456, -77.5, 77.5, 152, 252), "referencia/caixa_IP66", "ref")

if __name__ == "__main__":
  asm.save(OUT)
  glb = OUT.rsplit(".", 1)[0] + ".glb"
  asm.save(glb)
  print("escrito", OUT, "e", glb, "-", len(list(asm.traverse())), "nós")
