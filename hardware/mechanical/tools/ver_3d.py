#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Barco em 3D numa só página, para abrir no telemóvel ou no browser, mesmo sem internet.

Lê os modelos de build_madeira_v8.py e build_eletronica_v1.py e as medidas de lista_corte_4mm.py.
A página é leve de propósito: os componentes vão como caixas e cilindros com medidas, os cabos como
linhas, e é o browser (ver_3d.html) que faz a malha, o veio da madeira e as sombras. Só a madeira e
as peças de forma livre levam malha. Bombordo não ocupa espaço: é o espelho de estibordo.

Uso:  python3 tools/ver_3d.py [ficheiro.html]     (por omissão madeira_corte_4mm/05_Barco_em_3D.html)
Requer: cadquery
"""
import base64
import json
import math
import os
import re
import runpy
import struct
import sys

import cadquery as cq

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(AQUI), "madeira_corte_4mm", "05_Barco_em_3D.html")
sys.path.insert(0, AQUI)
import lista_corte_4mm as lista  # noqa: E402

ARESTA = math.cos(math.radians(50))        # dobra a partir da qual se desenha uma linha
PASSO = 20                                 # malhas a 1/20 mm
MATERIAIS = ["plastico", "borracha", "metal", "pcb", "perfurada", "tubo", "vidro", "espuma"]   # a madeira vem depois (8 + face * 3 + veio)

# o que se escreve em cada botão, com "Nomes" ligado: (texto, peça ou ponto). Por ordem de importância:
# num ecrã pequeno só cabem os primeiros.
ETIQUETAS = {
    "fora": [("Caixa estanque", "caixa_IP66_tampa"), ("Janela da câmara", "janela"), ("Antena LoRa", (466, 0, 340), "antena_LoRa_868"), ("Chave de corte", "chave_de_corte_EB"),
             ("Tampa da bateria", "casco_EB/P9_tampa_escotilha_bateria"), ("Tampa do motor", "casco_EB/P9_tampa_escotilha_motor"), ("Jato", (900, 117, 20), "referencia/jato_EB"),
             ("Tampa do jato", "tampa_jato_BB/J2_cima"), ("Travessa oca (cabos)", (485, -130, 186), "T2/TR5_cima"), ("Interruptor", "interruptor_eletronica"),
             ("Cintas da caixa", (300, -60, 251), "cintas_da_caixa")],
    "dentro": [("Bateria do motor", "LiPo_3S_5000_EB"), ("Chave de corte", "chave_de_corte_EB"), ("Fusível 30 A", "fusivel_motor_EB"), ("Relé 80 A", "rele_80A_EB"),
               ("ESC 40 A", "ESC_40A_EB"), ("Motor", "referencia/motor_EB"), ("Jato", (900, 117, 20), "referencia/jato_EB"), ("Caixa estanque", "caixa_IP66_tampa"),
               ("Cabo de 6 fios", (485, 84, 145), "cabo_6_fios_EB"), ("Fichas XT90", "ficha_XT90_bateria_EB")],
    "caixa": [("Raspberry Pi 4", (384, -21, 205), "raspberry_pi_4"), ("Bateria 2200", "bateria_eletronica_3S_2200"), ("ESP32 dos motores", "esp32_motores"), ("Rádio LoRa", "radio_LoRa32_868"),
              ("Antena GPS", "antena_gps"), ("Rumo (BNO055)", "bno055"), ("Ponte dos sensores", (386, -34, 214.4), "ponte_dos_sensores"), ("Bornes do casco direito", "bornes_EB"),
              ("Bornes do casco esquerdo", "bornes_BB"), ("Interruptor", "interruptor_eletronica"), ("Fusível 10 A", "fusivel_eletronica"), ("Fichas XT60", "ficha_XT60_eletronica"),
              ("Resistências", "divisores_de_tensao"), ("ADC (tensões)", "ads1015"), ("Câmara", "camara"), ("Bucins PG7", "bucim_PG7_cabo_EB")],
    "andares": [("Tampa, com borracha", "caixa_IP66_tampa"), ("Antena GPS", "antena_gps"), ("Suporte da antena", (349, -14, 231), "suporte_antena_gps"), ("GPS", "gps_neo8m"), ("Rádio LoRa", "radio_LoRa32_868"),
                ("Rumo (BNO055)", "bno055"), ("Ponte dos sensores", (386, -34, 214.4), "ponte_dos_sensores"), ("Raspberry Pi 4", "raspberry_pi_4"), ("ESP32 dos motores", "esp32_motores"),
                ("Placa de ligações", (330, 51, 171.6), "placa_de_ligacoes"), ("Bateria 2200", "bateria_eletronica_3S_2200"), ("Conversor de 5 V", "conversor_5V"), ("WAGO e condensador", "wago_5V"),
                ("Tabuleiro", (430, 40, 165), "tabuleiro"), ("Caixa", (353, 75, 190), "caixa_IP66_corpo"), ("Câmara e janela", "janela"), ("Bucins PG7", "bucim_PG7_cabo_EB")],
    "chave": [("Chave de corte (loop key)", "chave_de_corte_EB"), ("Tomada XT90-S", (527, 155.6, 156.5), "chave_tomada_EB"), ("Fichas XT90", "ficha_XT90_bateria_EB"),
              ("Fusível 30 A", "fusivel_motor_EB"), ("Bateria do motor", "LiPo_3S_5000_EB"), ("Base impressa", (526, 163.5, 150), "chave_base_EB"),
              ("Negativo, direto ao ESC", (443, 132.5, 122), "potencia_menos_EB"), ("Cabo de 6 fios", (512, 86.6, 132), "cabo_6_fios_EB"), ("Ficha de carga", "ficha_de_equilibrio_EB")],
    "motor": [("Relé 80 A", (647, 107.6, 122), "rele_80A_EB"), ("ESC 40 A", "ESC_40A_EB"), ("Módulo do relé", "modulo_MOSFET_EB"), ("Resistência 10 kΩ", "resistencia_10k_EB"),
              ("Motor", (771, 128, 27), "referencia/motor_EB"), ("Fichas de bala", "fichas_das_fases_EB"), ("Díodo", (683.5, 107.6, 116.6), "diodo_EB"), ("Ficha do ESC", "ficha_ESC_EB"),
              ("Camisa de água", "referencia/camisa_EB"), ("Emenda do negativo", "emenda_negativo_EB"), ("Jato", (900, 127, 20), "referencia/jato_EB"), ("Tubo da água", (720, 96, 51.5), "agua_2_EB"), ("Cabo de 6 fios", (612, 97, 133), "cabo_6_fios_EB")],
    "cabos": [("Caixa estanque", "caixa_IP66_corpo"), ("Cabo de 6 fios", (485, 70, 166), "cabo_6_fios_EB"), ("Bucins PG7", "bucim_PG7_cabo_BB"), ("Travessa oca", (485, -140, 186), "T2/TR5_cima"),
              ("Bateria do motor", (330, 146, 94), "LiPo_3S_5000_EB"), ("Fusível 30 A", "fusivel_motor_EB"), ("Chave de corte", "chave_de_corte_EB"), ("Relé 80 A", "rele_80A_EB"),
              ("ESC 40 A", "ESC_40A_EB"), ("Motor", "referencia/motor_EB"), ("Positivo do motor", (590, 139.5, 116), "potencia_1_EB"), ("Jato", "referencia/jato_EB"), ("Água", (814, 137, 70), "agua_1_EB")],
    # medidas contadas da frente do bloco e da face virada para o meio do barco; os números vêm dos cortes de build_madeira_v8.py
    "espuma": [("Bateria do motor", (341, 123, 142), "De 54,5 a 227,5 mm da frente e de 25 a 95 mm da face de dentro, com 66 mm de fundo."),
               ("Canal do cabo de 6 fios", (585, 87, 142), "De 273 a 415 mm da frente e de 11 a 37 mm da face de dentro, com 24 mm de fundo. Começa por baixo do furo do convés."),
               ("Canal da bateria ao motor", (460, 137, 142), "De 227,5 a 415 mm da frente e de 66 a 82 mm da face de dentro, com 30 mm de fundo."),
               ("Folga da chave de corte", (537, 153, 142), "De 308 a 366 mm da frente e de 66 a 97 mm da face de dentro, com 32 mm de fundo."),
               ("Relé e ESC", (685, 117, 142), "De 415 mm da frente até ao fim do bloco e de 26,5 a 81,5 mm da face de dentro, com 122 mm de fundo."),
               ("Motor e camisa", (770, 117, 142), "Nos últimos 44 mm, de 29 a 79 mm da face de dentro, até ao fundo do bloco."),
               ("Longarina L1", (440, 115, 142), "De 230 a 400 mm da frente e de 38 a 66 mm da face de dentro, com 8 mm de fundo. A L1 encaixa aqui."),
               ("Longarina L2", (222, 115, 142), "Nos primeiros 45 mm, de 38 a 66 mm da face de dentro, com 8 mm de fundo. A L2 encaixa aqui.")],
    "pecas": [],                                          # as referências do plano de corte, uma por peça
    "imprimir": [],                                       # de pecas_impressas.py
}


def menos(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vet(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def esc(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def uni(a):
    m = math.sqrt(esc(a, a)) or 1
    return (a[0] / m, a[1] / m, a[2] / m)


def malha(solidos, tol, ang, linhas):
    """malha sem vértices repetidos, com os triângulos virados para fora: (vértices, triângulos, arestas vivas)"""
    idx, vs, ts = {}, [], []
    for s in solidos:
        v, t = s.tessellate(tol, ang)
        novo = []
        for p in v:
            k = (round(p.x * PASSO), round(p.y * PASSO), round(p.z * PASSO))
            if k not in idx:
                idx[k] = len(vs)
                vs.append(k)
            novo.append(idx[k])
        t = [x for x in (tuple(novo[i] for i in y) for y in t) if len(set(x)) == 3]
        vol = sum(esc(vs[a], vet(vs[b], vs[c])) for a, b, c in t)
        ts += t if vol > 0 else [(a, c, b) for a, b, c in t]
    ls = []
    if linhas:
        lados = {}
        for a, b, c in ts:
            nrm = uni(vet(menos(vs[b], vs[a]), menos(vs[c], vs[a])))
            for u, v in ((a, b), (b, c), (c, a)):
                lados.setdefault((min(u, v), max(u, v)), []).append(nrm)
        ls = [k for k, ns in lados.items() if len(ns) != 2 or esc(*ns) < ARESTA]
    return vs, ts, ls


# ------------------------------------------------------------ vista "Peças" --
def afasta_madeira(grupo, nome, y, ref):
    """para onde vai cada peça quando se separam (popa, estibordo, cima)"""
    lado = 1 if y > 0 else -1
    fora = 1 if abs(y) > 117 else -1
    if grupo.startswith(("casco", "tampa")) or nome.endswith(("_EB", "_BB")):
        d = [0, lado * 170, 0]
        if ref == "P1":
            d[1] += lado * fora * 110
        d[2] = {"P2": -120, "P3": 190, "P10": 250, "P9": 320, "P11": 360, "P6": 60, "P7": 60, "P8": 60, "L1": 140, "L2": 140}.get(ref, 0)
        if nome.startswith("junta"):
            d[2] = 285
        d[0] = {"P4": 130, "P5": 70, "P12": -130, "J1": 300, "J2": 300, "J3": 350, "J4": 250}.get(ref, 0)
        if ref == "J2":
            d[2] = 60
        if ref == "J1":
            d[1] += lado * fora * 45
        if nome.startswith(("jato", "acoplador")):
            d[0] = 190
        if nome.startswith(("motor", "camisa", "bicos")):
            d[0] = 20
        return d
    if re.match(r"T\d", grupo):
        d = [0, 0, 150]
        if ref in ("TR1", "TR4"):
            d[0] = -45 if "vante" in nome else 45
        if ref in ("TR2", "TR5"):
            d[2] += 45 if "cima" in nome else -45
        if ref in ("TR3", "TR6"):
            d[1] = lado * 50
        return d
    return [0, 0, 240]


def afasta_eletronica(nome, z):
    if nome.endswith(("_EB", "_BB")) and not nome.startswith(("bornes", "bucim")):
        lado = 1 if nome.endswith("_EB") else -1
        return [0, lado * 170, 300 if nome.startswith("chave") else 90]
    fixo = {"caixa_IP66_corpo": [0, 0, 310], "caixa_IP66_tampa": [0, 0, 660], "caixa_IP66_fechos": [0, 60, 310], "cintas_da_caixa": [0, 0, 740], "janela": [-110, 0, 310], "camara": [-60, 0, 310],
            "interruptor_eletronica": [70, 0, 310], "antena_passagem_SMA": [90, 0, 310], "antena_LoRa_868": [120, 0, 310],
            "tabuleiro": [0, 0, 410], "fita_da_camara": [-30, 0, 340]}
    if nome.startswith("bucim"):
        return [70, 0, 310]
    return fixo.get(nome) or [0, 0, round(450 + (z - 160) * 1.5)]


# ---------------------------------------------------------- vista "Andares" --
ANDARES = [(300, ("caixa_IP66_tampa",)), (246, ("antena_gps", "suporte_antena_gps")), (214, ("gps_neo8m", "radio_LoRa32_868", "bno055")), (196, ("ponte", "espacadores")),
           (146, ("raspberry", "fichas_GPIO", "alimentacao")), (84, ("tabuleiro", "bateria_ele", "conversor", "wago", "condensador", "placa_de_lig", "bornes", "esp32", "ads1015", "divisores", "ligador", "ficha_XT60", "fusivel_ele"))]


def andar(nome):
    """quanto sobe cada peça quando a caixa se abre em andares; None se não se vê"""
    if nome == "janela":
        return [-70, 0, 0]
    if nome == "camara":
        return [-34, 0, 0]
    if nome.startswith(("bucim", "interruptor", "antena_passagem")):
        return [46, 0, 0]
    if nome == "caixa_IP66_corpo":
        return [0, 0, 0]
    return next(([0, 0, z] for z, quais in ANDARES if nome.startswith(quais)), None)


# --------------------------------------------------------------- juntar tudo --
CORES, EIXOS, dados = [], [], []           # tabelas partilhadas e o bloco binário das malhas
partes, indice = [], {}                    # indice: nome -> posição


def tabela(t, v):
    if v not in t:
        t.append(v)
    return t.index(v)


def n2(v):
    """número curto para o JSON"""
    v = round(v, 2)
    return int(v) if v == int(v) else v


def poe_malha(vs, ts, ls):
    dados.append(struct.pack("<%dh" % (3 * len(vs)), *[x for v in vs for x in v]) + struct.pack("<%dH" % (3 * len(ts)), *[x for t in ts for x in t])
                 + struct.pack("<%dH" % (2 * len(ls)), *[x for t in ls for x in t]))
    return [len(vs), len(ts), len(ls)]


def parte(nome, tipo, titulo, nota, afasta, formas=None, espelho=-1):
    indice[nome] = len(partes)
    partes.append([nome, tipo, titulo, nota, afasta, formas if espelho < 0 else espelho] + ([andar(nome)] if tipo == "elet" and andar(nome) else []))


OUTROS = {"motor": ("Motor", "Encosta por dentro da popa; a parte de 24 mm entra no furo e veda aí."), "motor_tampa": ("Tampa do motor", "Por aqui saem os três fios."),
          "camisa": ("Camisa de água do motor", "Alumínio, 32 mm por fora. A água entra num cotovelo e sai no outro."),
          "bicos": ("Cotovelos da camisa", "O de entrada tem de se rodar: como vem de fábrica, o tubo bate na madeira da popa."),
          "jato": ("Jato", "Desenhado a partir das fotografias. Fica todo por fora do casco."), "jato_latao": ("Parafusos e barrilete do jato", ""),
          "acoplador": ("Peça prateada que liga os veios", "")}


def madeira():
    sys.argv = ["build_madeira_v8.py"]
    asm = runpy.run_path(os.path.join(AQUI, "build_madeira_v8.py"), run_name="lib")["asm"]
    refs = {p["ref"]: ("%s · %s" % (p["ref"], p["nome"]), "%s mm · %d no total" % (lista.medidas(p), p["qtd"])) for p in lista.PECAS}
    refs["P12"] = ("Proa (P12, P13 e P14)", "Uma face por cima, uma por baixo e duas de lado, de 4 mm, à volta da espuma.")
    for filho in asm.children:
        grupo, nome = filho.name.split("/")
        if nome == "caixa_IP66":
            continue                                       # vem com a eletrónica, por dentro e por fora
        ref = (re.match(r"(P\d+|TR\d|L\d|C1|J\d)", nome) or [""])[0]
        tipo = "espuma" if "XPS" in nome else "junta" if "junta" in nome else "ref" if grupo == "referencia" else "madeira"
        k = nome.rsplit("_", 1)[0]
        titulo, nota = (("Espuma XPS", "Corta-se à mão, à medida.") if tipo == "espuma" else ("Junta de neopreno", "3 mm, à volta da escotilha.") if tipo == "junta"
                        else refs[ref] if ref else OUTROS[k])
        b = filho.obj.vals()[0].BoundingBox() if len(filho.obj.vals()) == 1 else filho.obj.combine().val().BoundingBox()
        d = afasta_madeira(grupo, nome, (b.ymin + b.ymax) / 2, ref)
        gemea = filho.name.replace("_BB", "_EB")
        if gemea != filho.name and gemea in indice and not grupo.startswith("T"):
            parte(filho.name, tipo, titulo, nota, d, espelho=indice[gemea])
            continue
        cor = {"espuma": (.66, .82, .93), "junta": (.09, .09, .10), "madeira": (.80, .60, .43)}.get(tipo)
        if tipo == "ref":
            cor, mat = {"motor": ((.02, .56, .70), "metal"), "motor_tampa": ((.07, .07, .08), "plastico"), "camisa": ((.12, .58, .24), "metal"), "bicos": ((.72, .56, .26), "metal"),
                        "jato": ((.05, .05, .06), "pcb"), "jato_latao": ((.78, .62, .30), "metal"), "acoplador": ((.80, .81, .83), "metal")}[k]
            mat = MATERIAIS.index(mat)
        elif tipo == "madeira":
            dim = [b.xlen, b.ylen, b.zlen]
            fino = dim.index(min(dim))                     # a direção da espessura mostra as folhas do contraplacado
            mat = 8 + 3 * fino + dim.index(max(dim))
        else:
            mat = MATERIAIS.index("espuma" if tipo == "espuma" else "borracha")
        curvo = tipo == "ref"
        vs, ts, ls = malha([s for v in filho.obj.vals() for s in v.Solids()], .12 if curvo else .3, .35 if curvo else .52, not curvo)
        lotes = [(mat, ts, ls)]
        if ref == "P12":                                   # a proa são várias faces num só corpo: cada uma com o veio à vista
            deitado = [t for t in ts if abs(uni(vet(menos(vs[t[1]], vs[t[0]]), menos(vs[t[2]], vs[t[0]])))[2]) > .7]
            lotes = [(8 + 3 * 2, deitado, ls), (8 + 3 * 1, [t for t in ts if t not in deitado], [])]
        parte(filho.name, tipo, titulo, nota, d, [[2, tabela(CORES, [round(255 * x) for x in cor] + [mt])] + poe_malha(vs, t, a) for mt, t, a in lotes])


def eletronica():
    sys.argv = ["build_eletronica_v1.py"]
    lib = runpy.run_path(os.path.join(AQUI, "build_eletronica_v1.py"), run_name="lib")
    from pecas_eletronica import CABOS, COMPS, COR, amostra

    def cor(nome):
        r = COR[nome]
        return tabela(CORES, [round(255 * x) for x in r[:3]] + [MATERIAIS.index(r[3])])

    def eixo(v):
        return tabela(EIXOS, [round(x, 4) + 0.0 for x in v])

    for nome, c in COMPS.items():
        zs = [f["c"][2] if f["tipo"] == "caixa" else f["p"][2] if f["tipo"] == "cil" else f["s"].Center().z for f in c.formas]
        d = afasta_eletronica(nome, sum(zs) / len(zs))
        gemea = nome[:-3] + "_EB"
        if nome.endswith("_BB") and c.espelho and gemea in indice:
            parte(nome, "elet", c.titulo, c.nota, d, espelho=indice[gemea])
            continue
        formas = []
        for f in c.formas:
            k = cor(f["cor"])
            if f["tipo"] == "caixa":
                formas.append([0, k] + [n2(x) for x in f["c"]] + [eixo(f["ex"]), eixo(f["ez"])] + [n2(x) for x in f["dim"]] + [n2(f["r"])])
            elif f["tipo"] == "cil":
                formas.append([1, k] + [n2(x) for x in f["p"]] + [eixo(f["e"]), n2(f["d"]), n2(f["d2"]), n2(f["h"])])
            else:
                igual = {"tabuleiro": "tabuleiro", "ponte": "ponte_dos_sensores"}.get(f["sub"]) if nome in ("tabuleiro", "ponte_dos_sensores") else None
                if igual:                                  # a malha já vem na vista "Imprimir": só muda de sítio
                    b, (x, y) = f["s"].BoundingBox(), MESA[igual][0]
                    formas.append([5, k, indice["imprimir/%s_1" % igual], n2(b.xmin - 400 - x), n2(b.ymin - y), n2(b.zmin)])
                else:
                    formas.append([2, k] + poe_malha(*malha(f["s"].Solids(), *((.15, .6) if nome.startswith("caixa") else (.1, .5)), False)))
        for t in c.textos:
            formas.append([3, t["txt"]] + [n2(x) for x in t["c"]] + [eixo(t["u"]), eixo(t["v"]), n2(t["larg"]), n2(t["alt"]), t["tinta"], t["fundo"]])
        parte(nome, "elet", c.titulo, c.nota, d, formas)
    for nome, c in CABOS.items():
        pts = [[round(x * 10) for x in q] for q in amostra(c.segs, passo_ang=17 if c.d > 3 else 22)]
        nota = "%s → %s · %s%.0f cm" % (c.de, c.para, c.seccao + " · " if c.seccao else "", max(1, c.comprimento / 10))
        gemea = nome[:-3] + "_EB"
        if nome.endswith("_BB") and gemea in indice and all(max(abs(a[0] - b[0]), abs(a[1] + b[1]), abs(a[2] - b[2])) < .01
                                                           for a, b in zip(c.pontos, CABOS[gemea].pontos)):
            parte(nome, "cabo", c.titulo, nota, [0, 0, 0], espelho=indice[gemea])
            continue
        plano = [pts[0]] + [[b[i] - a[i] for i in range(3)] for a, b in zip(pts, pts[1:])]     # diferenças: números mais curtos
        parte(nome, "cabo", c.titulo, nota, [0, 0, 0], [[4, cor(c.cor), n2(c.d), [x for q in plano for x in q]]])
    return lib


# canto de cada peça na vista "Imprimir": como saem da impressora, todas em cima da mesa
MESA = {"tabuleiro": [(-87, 8)], "ponte_dos_sensores": [(-87, -58)], "suporte_antena_gps": [(4, -36)], "janela_aro_exterior": [(-87, -102)], "janela_suporte_camara": [(-12, -102)],
        "chave_corte_base": [(61, -46), (61, -102)]}


def imprimir():
    from pecas_impressas import IMPRIMIR
    for f, (faz, qtd, titulo, nota) in IMPRIMIR.items():
        s = faz().val()
        b = s.BoundingBox()
        medidas = "%.0f × %.0f × %.0f mm" % (b.xlen, b.ylen, b.zlen)
        for k, (x, y) in enumerate(MESA[f]):
            m = malha(s.moved(cq.Location(cq.Vector(400 + x - b.xmin, y - b.ymin, -b.zmin))).Solids(), .08, .45, True)
            parte("imprimir/%s_%d" % (f, k + 1), "imp", titulo, "%s · %s · %s" % (medidas, "imprimir %d" % qtd, nota), [0, 0, 0], [[2, tabela(CORES, [242, 102, 20, 0])] + poe_malha(*m)])
        ETIQUETAS["imprimir"].append(("%s, %s × %s" % (titulo if qtd == 1 else "%d × %s" % (qtd, titulo), *(("%g" % (round(v * 2) / 2)).replace(".", ",") for v in (b.xlen, b.ylen))), "imprimir/%s_1" % f))


if __name__ == "__main__":
    imprimir()
    madeira()
    eletronica()
    vistas = set()
    for n, i in indice.items():                            # uma etiqueta por referência do plano de corte
        ref = (re.match(r"[^/]+/(P\d+|TR\d|L\d|C1|J\d)_", n) or [0, ""])[1]
        if ref and ref not in vistas and "_BB/" not in n:
            vistas.add(ref)
            ETIQUETAS["pecas"].append((ref, n))
    # cada etiqueta: [texto, onde aponta, o que abre ao tocar (peça ou uma nota)]
    etiquetas = {m: [[t] + [indice.get(x, x) if isinstance(x, str) else x for x in resto] for t, *resto in v] for m, v in ETIQUETAS.items()}
    assert all(not isinstance(e[1], str) for v in etiquetas.values() for e in v), "etiqueta para uma peça que não existe"
    tudo = {"cores": CORES, "eixos": EIXOS, "partes": partes, "etiquetas": etiquetas}
    html = open(os.path.join(AQUI, "ver_3d.html"), encoding="utf-8").read()
    texto = json.dumps(tudo, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    malhas = base64.b64encode(b"".join(dados)).decode()
    html = html.replace('"@MODELO@"', texto).replace("@MALHAS@", malhas)
    open(SAIDA, "w", encoding="utf-8").write(html)
    print("escrito %s: %d KB (%d de medidas, %d de malhas), %d peças" % (SAIDA, len(html.encode()) // 1024, len(texto) // 1024, len(malhas) // 1024, len(partes)))
