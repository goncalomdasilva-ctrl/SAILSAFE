#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera assets/sailsafe.glb, o modelo 3D do site, a partir do CAD atual do barco.

Lê build_madeira_v8.py e build_eletronica_v1.py (hardware/mechanical/tools), por isso o site mostra
o mesmo barco que vai para o carpinteiro e a mesma eletrónica da página 3D. O ficheiro é leve de
propósito: bombordo é o espelho de estibordo, as cores vêm de uma paleta de 64 pontos (um só
material para quase tudo) e as posições vão em inteiros de 16 bits.

Cada nó chama-se peça__material. O nome da peça é a chave de PARTS em assets/js/data.js, e em
`extras` vai para onde a peça se afasta na vista explodida.

Uso:  python3 build_model.py [ficheiro.glb]
Requer: cadquery, numpy, pillow
"""
import io
import json
import math
import os
import random
import re
import runpy
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(os.path.dirname(AQUI), "hardware", "mechanical", "tools")
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "assets", "sailsafe.glb")
sys.path.insert(0, CAD)

CX = 407.5                       # centro do desenho, em mm: fica em x = 0 no site
PASSO = 20                       # posições a 1/20 mm
SUAVE = math.cos(math.radians(37))

# --------------------------------------------------- que peça do CAD vai para que peça do site --
# (expressão, peça, para onde se afasta na vista explodida, em mm: popa, estibordo, cima)
MADEIRA = [
    (r"casco_\w+/(P1_|P2_|P4_|P12_)", "casco{}", (0, 0, -80)),
    (r"casco_\w+/P3_", "conves{}", (0, 0, 115)),
    (r"casco_\w+/P5_", "reforco_popa{}", (75, 0, 20)),
    (r"casco_\w+/(P6_|P7_|P8_)", "alojamento{}", (0, 0, 60)),
    (r"casco_\w+/L\d_", "longarinas{}", (0, 0, 85)),
    (r"casco_\w+/XPS", "espuma{}", (0, 0, 15)),
    (r"casco_\w+/.*bateria", "escotilha_bateria{}", (0, 0, 195)),
    (r"casco_\w+/.*motor", "escotilha_motor{}", (0, 0, 195)),
    (r"T1/", "travessa_T1", (-60, 0, 165)),
    (r"T2/", "travessa_T2", (0, 0, 145)),
    (r"T3/", "travessa_T3", (60, 0, 165)),
    (r"tampa_jato", "tampa_jato{}", (120, 0, 45)),
    (r"referencia/(motor|acoplador)", "motor{}", (35, 0, 0)),
    (r"referencia/(camisa|bicos)", "camisa{}", (75, 0, 0)),
    (r"referencia/jato", "waterjet{}", (170, 0, 0)),
    (r"caixa_IP66_apoio", "apoios_caixa", (0, 0, 180)),
]
ELETRONICA = [
    (r"caixa_IP66_(corpo|fechos)", "caixa_IP66", (0, 0, 235)),
    (r"caixa_IP66_tampa", "caixa_tampa", (0, 0, 500)),
    (r"cintas", "cintas_caixa", (0, 0, 545)),
    (r"janela", "janela_camara", (-130, 0, 235)),
    (r"(camara|fita_da_camara)", "camara", (-75, 0, 242)),
    (r"bucim", "bucins", (90, 0, 235)),
    (r"tabuleiro", "tabuleiro", (0, 0, 312)),
    (r"(ponte_dos|espacadores|suporte_antena)", "ponte_sensores", (0, 0, 395)),
    (r"(bateria_eletronica|ficha_XT60|fusivel_eletronica)", "bateria_eletronica", (-30, 0, 338)),
    (r"interruptor", "interruptor", (120, 0, 235)),
    (r"(conversor|wago|condensador)", "conversor_5V", (0, -45, 338)),
    (r"(raspberry|fichas_GPIO|alimentacao_do_Pi|usb_pi)", "raspberry_pi_4", (0, 0, 362)),
    (r"(placa_de_ligacoes|bornes|divisores|ligador)", "placa_ligacoes", (0, 40, 330)),
    (r"(esp32|usb_esp32)", "esp32_devkit", (0, 40, 358)),
    (r"ads1015", "ads1015", (0, 40, 358)),
    (r"bno055", "bno055_imu", (0, 0, 415)),
    (r"(gps_neo8m|antena_gps)", "gps_modulo", (0, 0, 435)),
    (r"(radio_LoRa|usb_radio|rabicho)", "radio_lora", (0, 0, 420)),
    (r"antena_(passagem|LoRa)", "antena_lora", (150, 0, 270)),
    (r"(LiPo_3S_5000|ficha_XT90|ficha_de_equilibrio)", "bateria_5000{}", (0, 0, 150)),
    (r"fusivel_motor", "fusivel{}", (0, 0, 165)),
    (r"(chave_|arco_da_chave)", "chave_corte{}", (0, 0, 250)),
    (r"(painel|modulo|rele|resistencia|diodo)", "rele{}", (0, 0, 150)),
    (r"(ESC_|ficha_ESC)", "esc{}", (0, 0, 175)),
    # cabos
    (r"agua_", "tubos_agua{}", (90, 0, 20)),
    (r"cabo_6_fios", "cabo_6_fios{}", (0, 0, 120)),
    (r".*_caixa_", "cabos_caixa", (0, 0, 350)),
    (r".*_(EB|BB)$", "cabos_casco{}", (0, 0, 150)),
    (r"", "cabos_caixa", (0, 0, 350)),
]

# acabamento: (rugosidade, metal)
ACABAMENTO = {"plastico": (.46, 0), "borracha": (.88, 0), "metal": (.27, 1), "pcb": (.38, 0), "perfurada": (.5, 0), "tubo": (.14, 0), "vidro": (.06, 0), "espuma": (.95, 0)}
RUGOSO = {"caixa": .55, "lipo": .3, "aluminio": .42, "blindagem": .36, "tabuleiro": .6, "laranja": .52, "manga": .5, "tubo": .14}
OPACO = {"acrilico": .22, "wago": .5}
REFERENCIA = {"motor": ("azul_motor", (.02, .56, .70), "metal"), "motor_tampa": ("preto_motor", (.07, .07, .08), "plastico"), "camisa": ("verde_camisa", (.12, .58, .24), "metal"),
              "bicos": ("latao", (.72, .56, .26), "metal"), "jato": ("preto_jato", (.045, .045, .05), "plastico"), "jato_latao": ("latao_jato", (.78, .62, .30), "metal"),
              "acoplador": ("aco", (.80, .81, .83), "metal")}


# ---------------------------------------------------------------------- contas com vetores --
def soma(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def vet(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def esc(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def uni(a):
    m = math.sqrt(esc(a, a)) or 1
    return (a[0] / m, a[1] / m, a[2] / m)


def lado(a):
    return uni(vet(a, (0, 0, 1) if abs(a[2]) < .9 else (1, 0, 0)))


# ------------------------------------------------------------------------------- a malha --
class Malha:
    """vértices (posição, normal, uv) e triângulos de uma peça num material"""

    def __init__(self):
        self.v, self.t = [], []

    def ponto(self, p, n, uv):
        self.v.append((p, n, uv))
        return len(self.v) - 1

    def tri(self, a, b, c):                      # virado para o lado das normais
        A, B, C = self.v[a], self.v[b], self.v[c]
        n = vet(soma(B[0], A[0], -1), soma(C[0], A[0], -1))
        if esc(n, n) < 1e-9:
            return
        self.t.append((a, b, c) if esc(n, soma(soma(A[1], B[1]), C[1])) >= 0 else (a, c, b))

    def quad(self, a, b, c, d):
        self.tri(a, b, c)
        self.tri(a, c, d)

    def bloco(self, c, X, Z, dim, r, uv):
        """caixa com as arestas boleadas; as muito pequenas ficam de aresta viva"""
        r = 0 if max(dim) < 3.2 else r
        E, h = (X, vet(Z, X), Z), [x / 2 for x in dim]
        b = len(self.v)
        for e in range(3):
            f, g, n = (e + 1) % 3, (e + 2) % 3, E[e]
            for s in (-1, 1):
                for u in (-1, 1):
                    for w in (-1, 1):
                        p = soma(soma(soma(c, n, s * h[e]), E[f], u * (h[f] - r)), E[g], w * (h[g] - r))
                        self.ponto(p, soma((0, 0, 0), n, s), uv)

        def V(e, s, u, w):
            return b + e % 3 * 8 + (4 if s > 0 else 0) + (2 if u > 0 else 0) + (1 if w > 0 else 0)
        for e in range(3):
            for s in (-1, 1):
                self.quad(V(e, s, -1, -1), V(e, s, 1, -1), V(e, s, 1, 1), V(e, s, -1, 1))
        if r < .02:
            return
        for e in range(3):
            for s in (-1, 1):
                for u in (-1, 1):
                    self.quad(V(e, s, u, -1), V(e, s, u, 1), V(e + 1, u, 1, s), V(e + 1, u, -1, s))
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    self.tri(V(0, x, y, z), V(1, y, z, x), V(2, z, x, y))

    def rolo(self, p, e, d, d2, h, uv):
        """cilindro ou cone, com um chanfro fino nas pontas dos maiores"""
        m = max(d, d2)
        n = 5 if m < 1 else 6 if m < 2.6 else 10 if m < 5 else 14 if m < 13 else 24
        u = lado(e)
        w, r, s = vet(e, u), d / 2, d2 / 2
        k = (r - s) / h
        q = math.hypot(1, k)
        c = min(.35, h * .25, min(r, s) * .25) if m > 3.4 else 0
        b = len(self.v)
        for i in range(n):
            a = 2 * math.pi * i / n
            v = tuple(u[j] * math.cos(a) + w[j] * math.sin(a) for j in range(3))
            t = tuple((v[j] + e[j] * k) / q for j in range(3))
            self.ponto(soma(p, v, r - c), (-e[0], -e[1], -e[2]), uv)
            self.ponto(soma(soma(p, v, r), e, c), t, uv)
            self.ponto(soma(soma(p, v, s), e, h - c), t, uv)
            self.ponto(soma(soma(p, v, s - c), e, h), e, uv)
        for i in range(n):
            a, g = b + 4 * i, b + 4 * ((i + 1) % n)
            self.quad(a + 1, g + 1, g + 2, a + 2)
            if c:
                self.quad(a, g, g + 1, a + 1)
                self.quad(a + 2, g + 2, g + 3, a + 3)
            if i > 1:
                self.tri(b, a - 4, a)
                self.tri(b + 3, a - 1, a + 3)

    def fio(self, L, d, uv):
        """tubo ao longo da linha do cabo, sem torcer"""
        n, b, r = 9 if d > 4 else 7 if d > 2.5 else 5, len(self.v), d / 2
        T = []
        for i, p in enumerate(L):
            a = uni(soma(p, L[i - 1], -1)) if i else (0, 0, 0)
            c = uni(soma(L[i + 1], p, -1)) if i < len(L) - 1 else (0, 0, 0)
            T.append(uni(soma(a, c)))
        u = lado(T[0])
        for i, p in enumerate(L):
            u = uni(soma(u, T[i], -esc(u, T[i])))
            w = vet(T[i], u)
            for j in range(n):
                a = 2 * math.pi * j / n
                v = tuple(u[k] * math.cos(a) + w[k] * math.sin(a) for k in range(3))
                self.ponto(soma(p, v, r), v, uv)
            if i:
                for j in range(n):
                    k = (j + 1) % n
                    self.quad(b + (i - 1) * n + j, b + (i - 1) * n + k, b + i * n + k, b + i * n + j)
        for i, s in ((0, -1), (len(L) - 1, 1)):
            c = [self.ponto(self.v[b + i * n + j][0], soma((0, 0, 0), T[i], s), uv) for j in range(n)]
            for j in range(2, n):
                self.tri(c[0], c[j - 1], c[j])

    def solidos(self, sols, tol, ang, uv):
        """sólidos do CAD; `uv` é um par ou uma função (posição, normal da face) → par"""
        for s in sols:
            vs, ts, idx = [], [], {}
            v, t = s.tessellate(tol, ang)
            novo = []
            for p in v:
                k = (round(p.x * PASSO), round(p.y * PASSO), round(p.z * PASSO))
                if k not in idx:
                    idx[k] = len(vs)
                    vs.append((k[0] / PASSO, k[1] / PASSO, k[2] / PASSO))
                novo.append(idx[k])
            ts = [x for x in (tuple(novo[i] for i in y) for y in t) if len(set(x)) == 3]
            if sum(esc(vs[a], vet(vs[b], vs[c])) for a, b, c in ts) < 0:
                ts = [(a, c, b) for a, b, c in ts]
            N = [vet(soma(vs[b], vs[a], -1), soma(vs[c], vs[a], -1)) for a, b, c in ts]
            U = [uni(n) for n in N]
            de = [[] for _ in vs]
            for i, x in enumerate(ts):
                for j in x:
                    de[j].append(i)
            feitos = {}
            for i, x in enumerate(ts):
                ids = []
                for j in x:                          # arredonda só as dobras suaves (tubos, furos, cantos)
                    n = (0, 0, 0)
                    for g in de[j]:
                        if esc(U[g], U[i]) > SUAVE:
                            n = soma(n, N[g])
                    n = uni(n)
                    q = uv(vs[j], U[i]) if callable(uv) else uv
                    k = (j, round(n[0] * 40), round(n[1] * 40), round(n[2] * 40), q)
                    if k not in feitos:
                        feitos[k] = self.ponto(vs[j], n, q)
                    ids.append(feitos[k])
                self.tri(*ids)


# --------------------------------------------------------------------- cores, numa paleta --
PALETA = []                                          # (nome, cor, rugosidade, metal, opacidade)


def da_paleta(nome, cor, acabamento):
    """centro do ponto desta cor na paleta, em 16 bits"""
    chave = (nome, acabamento)
    nomes = [p[0] for p in PALETA]
    if chave not in nomes:
        r, m = ACABAMENTO[acabamento]
        PALETA.append((chave, cor, RUGOSO.get(nome, r), m, OPACO.get(nome, 1)))
        nomes.append(chave)
    i = nomes.index(chave)
    return (round((i % 8 + .5) / 8 * 65535), round((i // 8 + .5) / 8 * 65535))


def material(acabamento):
    return {"pcb": "placa", "perfurada": "perfurada", "vidro": "vidro", "espuma": "espuma"}.get(acabamento, "pecas")


# --------------------------------------------------------------------------------- peças --
PECAS = {}                                           # nome -> {material: Malha}
AFASTA, ESPELHO, LETRAS = {}, {}, []                 # LETRAS: (peça, letreiro)


def malha_de(peca, mat):
    return PECAS.setdefault(peca, {}).setdefault(mat, Malha())


def destino(tabela, nome):
    for expr, peca, d in tabela:
        if re.match(expr, nome):
            lado_ = "_esq" if "_BB" in nome else "_dir"
            peca = peca.format(lado_)
            AFASTA[peca] = (d[0], -d[1] if peca.endswith("_esq") else d[1], d[2])
            return peca
    raise SystemExit("peça sem destino: " + nome)


def madeira():
    sys.argv = ["build_madeira_v8.py"]
    asm = runpy.run_path(os.path.join(CAD, "build_madeira_v8.py"), run_name="lib")["asm"]
    for filho in asm.children:
        grupo, nome = filho.name.split("/")
        if nome == "caixa_IP66":
            continue                                 # vem com a eletrónica, por dentro e por fora
        peca = destino(MADEIRA, filho.name)
        if peca.endswith("_esq"):                    # o casco de bombordo é o espelho do outro
            ESPELHO[peca] = peca[:-4] + "_dir"
            continue
        sols = [s for v in filho.obj.vals() for s in v.Solids()]
        k = nome.rsplit("_", 1)[0]
        if grupo == "referencia":
            cor, rgb, acab = REFERENCIA[k]
            malha_de(peca, material(acab)).solidos(sols, .1, .3, da_paleta(cor, rgb, acab))
        elif "XPS" in nome:
            malha_de(peca, "espuma").solidos(sols, .3, .52, da_paleta("xps", (.62, .80, .92), "espuma"))
        elif "junta" in nome:
            malha_de(peca, "pecas").solidos(sols, .3, .52, da_paleta("neopreno", (.06, .06, .065), "borracha"))
        else:
            for s in sols:
                b = s.BoundingBox()
                mi, dim = (b.xmin, b.ymin, b.zmin), (b.xlen, b.ylen, b.zlen)
                proa = nome.startswith("P12")
                fino = dim.index(min(dim))
                veio = dim.index(max(dim))
                sorte = random.Random(filho.name)
                su, sv = sorte.randrange(-1500, 700), sorte.randrange(-700, 700)

                def uv(p, n, fino=fino, veio=veio, mi=mi, su=su, sv=sv, proa=proa):
                    f = (2 if abs(n[2]) > .7 else 1) if proa else fino
                    o = 3 - f - veio
                    if abs(n[f]) > .5:                # face: comprimento e largura, com um desvio por peça
                        return (round((p[veio] + su) * PASSO), round((p[o] + sv) * PASSO))
                    ao_longo = o if abs(n[veio]) > .5 else veio
                    return (round((p[ao_longo] + su) * PASSO), -32000 + round((p[f] - mi[f]) * PASSO))
                malha_de(peca, "madeira").solidos([s], .3, .52, uv)


def eletronica():
    sys.argv = ["build_eletronica_v1.py"]
    runpy.run_path(os.path.join(CAD, "build_eletronica_v1.py"), run_name="lib")
    from pecas_eletronica import CABOS, COMPS, COR, amostra

    def cor(nome):
        r = COR[nome]
        return material(r[3]), da_paleta(nome, r[:3], r[3])

    def gemeo(n):
        """o cabo de bombordo é igual ao outro, visto ao espelho?"""
        o = CABOS.get(n[:-3] + "_EB")
        return bool(o) and len(o.pontos) == len(CABOS[n].pontos) and all(
            max(abs(a[0] - b[0]), abs(a[1] + b[1]), abs(a[2] - b[2])) < .01 for a, b in zip(CABOS[n].pontos, o.pontos))

    itens = {}
    for n in list(COMPS) + list(CABOS):
        itens.setdefault(destino(ELETRONICA, n), []).append(n)
    for peca, nomes in itens.items():
        if peca.endswith("_esq") and all(COMPS[n].espelho if n in COMPS else gemeo(n) for n in nomes):
            ESPELHO[peca] = peca[:-4] + "_dir"
            continue
        for n in nomes:
            if n in CABOS:
                c = CABOS[n]
                mat, uv = cor(c.cor)
                malha_de(peca, mat).fio(amostra(c.segs, passo_ang=20 if c.d > 3 else 30), c.d, uv)
                continue
            for f in COMPS[n].formas:
                mat, uv = cor(f["cor"])
                m = malha_de(peca, mat)
                if f["tipo"] == "caixa":
                    m.bloco(f["c"], uni(f["ex"]), uni(f["ez"]), f["dim"], f["r"], uv)
                elif f["tipo"] == "cil":
                    m.rolo(f["p"], uni(f["e"]), f["d"], f["d2"], f["h"], uv)
                else:
                    m.solidos(f["s"].Solids(), *((.2, .6) if n.startswith("caixa") else (.12, .5)), uv)
            LETRAS.extend((peca, t) for t in COMPS[n].textos)


# ----------------------------------------------------------------------------- letreiros --
def letreiros():
    """todos os letreiros numa só imagem; devolve-a em PNG"""
    W, x, y, alto, onde, desenha = 1024, 2, 2, 0, {}, []
    for _, t in LETRAS:                              # primeiro o lugar de cada um, para saber a altura da imagem
        chave = t["txt"] + t["fundo"]
        if chave not in onde:
            e = min(330 / t["larg"], 110 / t["alt"], 14)
            w, h = math.ceil(t["larg"] * e), math.ceil(t["alt"] * e)
            if x + w + 2 > W:
                x, y, alto = 2, y + alto + 4, 0
            onde[chave] = (x, y, w, h)
            desenha.append(t)
            x, alto = x + w + 4, max(alto, h)
    H = (y + alto + 5) // 4 * 4
    im = Image.new("RGB", (W, H), "#222222")
    d = ImageDraw.Draw(im)
    tipo = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    for t in desenha:
        x, y, w, h = onde[t["txt"] + t["fundo"]]
        d.rectangle((x - 2, y - 2, x + w + 1, y + h + 1), fill="#" + t["fundo"])
        linhas = t["txt"].split("\n")
        for i, s in enumerate(linhas):
            q = h / (len(linhas) + .35) * (.72 if i else .84)
            q *= min(1, w * .9 / max(1, ImageFont.truetype(tipo, 100).getlength(s) * q / 100))
            d.text((x + w / 2, y + h * (i + .62) / (len(linhas) + .2)), s, font=ImageFont.truetype(tipo, max(4, round(q))), fill="#" + t["tinta"], anchor="mm")

    def quadro(peca, t, u, v, n, c):
        a, b, w, h = onde[t["txt"] + t["fundo"]]
        m = malha_de(peca, "letreiros")
        m.quad(*[m.ponto(soma(soma(c, u, p * t["larg"] / 2), v, q * t["alt"] / 2), n,
                         (round((a + w * (p + 1) / 2) / W * 65535), round((b + h * (1 - q) / 2) / H * 65535))) for p, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    for peca, t in LETRAS:
        n = uni(vet(t["u"], t["v"]))
        quadro(peca, t, t["u"], t["v"], n, t["c"])
        gemea = peca[:-4] + "_esq"
        if ESPELHO.get(gemea) == peca:               # ao espelho o texto ficava ao contrário: escreve-se outra vez
            v, n = (t["v"][0], -t["v"][1], t["v"][2]), (n[0], -n[1], n[2])
            quadro(gemea, t, vet(v, n), v, n, (t["c"][0], -t["c"][1], t["c"][2]))
    return png(im.quantize(128))


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def paleta():
    """duas imagens de 8 × 8: a cor e, na segunda, rugosidade (verde) e metal (azul)"""
    assert len(PALETA) <= 64, "a paleta só tem 64 cores"
    a, b = Image.new("RGBA", (8, 8), (255, 0, 255, 255)), Image.new("RGB", (8, 8), (255, 128, 0))
    for i, (_, c, r, m, o) in enumerate(PALETA):
        a.putpixel((i % 8, i // 8), tuple(round(255 * x) for x in c) + (round(255 * o),))
        b.putpixel((i % 8, i // 8), (255, round(255 * r), round(255 * m)))
    return png(a), png(b)


# ------------------------------------------------------------------------ o ficheiro GLB --
def escreve():
    letras = letreiros()
    cores, brilho = paleta()
    bin_, vistas, acess, malhas, nos = bytearray(), [], [], [], []

    def vista(dados, **k):
        while len(bin_) % 4:
            bin_.append(0)
        vistas.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(dados), **k))
        bin_.extend(dados)
        return len(vistas) - 1
    materiais = [
        dict(name="pecas", pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))),
        dict(name="placa", pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))),
        dict(name="perfurada", pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))),
        dict(name="vidro", alphaMode="BLEND", pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))),
        dict(name="espuma", pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.95)),
        dict(name="madeira", pbrMetallicRoughness=dict(baseColorFactor=[.58, .34, .16, 1], metallicFactor=0, roughnessFactor=.5)),
        dict(name="letreiros", pbrMetallicRoughness=dict(baseColorTexture=dict(index=2), metallicFactor=0, roughnessFactor=.45)),
    ]
    ordem = [m["name"] for m in materiais]
    nt = nv = 0
    onde = {}
    for peca, mats in PECAS.items():
        for mat, m in mats.items():
            assert len(m.v) < 65536, peca
            pos = [(round(p[0] * PASSO), round(p[2] * PASSO), round(-p[1] * PASSO)) for p, _, _ in m.v]
            f = "<hhhxxbbbx" + ("hh" if mat == "madeira" else "HH")
            dados = b"".join(struct.pack(f, *p, *(max(-127, min(127, round(127 * x))) for x in (n[0], n[2], -n[1])), *uv) for p, (_, n, uv) in zip(pos, m.v))
            v = vista(dados, byteStride=16, target=34962)
            i = vista(struct.pack("<%dH" % (3 * len(m.t)), *[k for t in m.t for k in t]), target=34963)
            a = len(acess)
            acess += [dict(bufferView=v, componentType=5122, count=len(pos), type="VEC3", min=[min(p[k] for p in pos) for k in range(3)], max=[max(p[k] for p in pos) for k in range(3)]),
                      dict(bufferView=v, byteOffset=8, componentType=5120, normalized=True, count=len(pos), type="VEC3"),
                      dict(bufferView=v, byteOffset=12, componentType=5122, count=len(pos), type="VEC2") if mat == "madeira" else
                      dict(bufferView=v, byteOffset=12, componentType=5123, normalized=True, count=len(pos), type="VEC2"),
                      dict(bufferView=i, componentType=5123, count=3 * len(m.t), type="SCALAR")]
            malhas.append(dict(name=peca + "__" + mat, primitives=[dict(attributes=dict(POSITION=a, NORMAL=a + 1, TEXCOORD_0=a + 2), indices=a + 3, material=ordem.index(mat))]))
            onde[peca, mat] = len(malhas) - 1
            nt, nv = nt + len(m.t), nv + len(m.v)
    e = .001 / PASSO

    def no(peca, mat, malha, espelho):
        d = AFASTA[peca]
        nos.append(dict(name=peca + "__" + mat, mesh=malha, translation=[-CX / 1000, 0, 0], scale=[e, e, -e if espelho else e],
                        extras=dict(afasta=[d[0] / 1000, d[2] / 1000, -d[1] / 1000])))
    for (peca, mat), i in onde.items():
        no(peca, mat, i, False)
        for g, o in ESPELHO.items():
            if o == peca and mat != "letreiros":
                no(g, mat, i, True)
    imagens = [dict(bufferView=vista(x), mimeType="image/png") for x in (cores, brilho, letras)]
    while len(bin_) % 4:
        bin_.append(0)
    g = dict(asset=dict(version="2.0", generator="SAILSAFE build_model.py"), extensionsUsed=["KHR_mesh_quantization"], extensionsRequired=["KHR_mesh_quantization"],
             scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=malhas, materials=materiais, accessors=acess, bufferViews=vistas, buffers=[dict(byteLength=len(bin_))],
             samplers=[dict(magFilter=9728, minFilter=9728, wrapS=33071, wrapT=33071), dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)],
             images=imagens, textures=[dict(sampler=0, source=0), dict(sampler=0, source=1), dict(sampler=1, source=2)])
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(SAIDA, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    print("escrito %s: %d kB, %d peças, %d malhas, %d nós, %d triângulos, %d vértices, %d cores" % (
        SAIDA, os.path.getsize(SAIDA) // 1024, len({n["name"].split("__")[0] for n in nos}), len(malhas), len(nos), nt, nv, len(PALETA)))
    return nt


if __name__ == "__main__":
    madeira()
    eletronica()
    escreve()
    if "-v" in os.environ.get("SS", ""):
        for p, m in sorted(PECAS.items(), key=lambda x: -sum(len(k.t) for k in x[1].values())):
            print("%-24s" % p, {k: len(x.t) for k, x in m.items()})
