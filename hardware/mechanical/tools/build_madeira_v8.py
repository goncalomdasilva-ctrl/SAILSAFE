#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAILSAFE - modelo de construção em madeira v8 (contraplacado 4 mm; travessas T1/T3 e reforço da popa em 8 mm) (gerado, não editar à mão).

Cada peça da lista de corte é um sólido com nome próprio, dentro de cada
casco ficam os núcleos de XPS e por cima as escotilhas e as travessas.
Contornos iguais aos da lista de corte R3 (2026-12-23); as aberturas da P3, P4,
P5, P8, TR4 e TR5 são lidas de lista_corte_4mm.py. A espuma é só indicativa:
corta-se à mão, à medida dos cabos, ESCs, baterias e motores.

Sistema de coordenadas (mm): X proa->popa, Y bombordo(-)/estibordo(+),
Z quilha->cima. Convés a z = 146.

Uso:  python3 build_madeira_v8.py [saida.step]
Requer: cadquery (pip install cadquery)
"""
import sys
import cadquery as cq

from lista_corte_4mm import PECAS

OUT = sys.argv[1] if len(sys.argv) > 1 else "SAILSAFE_madeira_v8.step"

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
        elif a[0] == "vao":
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
    lon_proa = box(200, 245, 107, 127, 132, 142)
    lon_re = box(430, 600, 107, 127, 132, 142)
    p["longarina_proa"] = lon_proa
    p["longarina_re"] = lon_re

    # núcleo de XPS da zona plana, com os rebaixos
    xps = box(200, 792, 63, 171, 4, 142)
    xps = xps.cut(box(254.5, 427.5, 88, 158, 76, 142))   # alojamento da bateria
    xps = xps.cut(box(615, 792, 89.5, 144.5, 20, 142))   # cavidade do motor + ESC
    xps = xps.cut(lon_proa).cut(lon_re)
    xps = hole_z(xps, 485, 85, 12)                       # passagem dos cabos
    p["XPS_nucleo"] = xps

    # proa X 0..200: cunha com 4 faces planas, pele de 4 mm por fora
    fora = (cq.Workplane("YZ").workplane(offset=200).center(117, 73).rect(116, 146)
            .workplane(offset=-200).center(0, -4).rect(5, 94).loft())
    # faces interiores = cada face exterior desviada 4 mm para dentro (planos exatos)
    dentro = (cq.Workplane("YZ").workplane(offset=200).center(117, 72.990).rect(107.698, 137.931)
              .workplane(offset=-192).center(0, 69.150 - 72.990).rect(1.138, 88.011).loft())
    p["P12_P13_P14_pele_proa"] = fora.cut(dentro)
    p["XPS_proa"] = dentro

    # escotilhas: aro (P10), junta de neopreno, tampa (P9), moldura 8x8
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
        mold = box(x0 + 16, x1 - 16, y0 + 16, y1 - 16, 157, 165).cut(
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

# ------------------------------------------------- apoio da caixa IP66 ------
for i, (x0, y0) in enumerate(((250, 58), (250, -78), (434, 58), (434, -78)), 1):
    add(box(x0, x0 + 24, y0, y0 + 20, 146, 152), "caixa_IP66_apoio/calco_%d" % i, "ripa")
add(box(252, 456, -77.5, 77.5, 152, 252), "referencia/caixa_IP66", "ref")

if __name__ == "__main__":
  asm.save(OUT)
  glb = OUT.rsplit(".", 1)[0] + ".glb"
  asm.save(glb)
  print("escrito", OUT, "e", glb, "-", len(list(asm.traverse())), "nós")
