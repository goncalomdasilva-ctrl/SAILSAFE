# -*- coding: utf-8 -*-
"""Componentes e cabos da eletrónica do SAILSAFE (biblioteca de build_eletronica_v1.py).

Cada componente é um `Comp`: caixas, cilindros e sólidos num referencial próprio, com cor
e material, mais as `portas` (onde cada cabo entra). Um `Cabo` é uma linha de pontos com
os cantos arredondados. Guardar a linha, e não só o sólido, é o que permite medir o
comprimento, conferir o raio de curvatura e provar que as duas pontas estão ligadas.

As medidas são de folhas de dados, das medições registadas no log ou de anúncios das lojas;
as que não estão confirmadas na peça real estão assinaladas em build_eletronica_v1.py.
Requer: cadquery
"""
import math
import cadquery as cq

V = cq.Vector

# nome: (r, g, b, material). O material só conta na página 3D.
COR = {
    "pcb_verde": (.05, .33, .17, "pcb"), "pcb_preta": (.06, .07, .09, "pcb"), "pcb_azul": (.06, .19, .45, "pcb"),
    "pcb_roxa": (.27, .13, .42, "pcb"), "perfurada": (.07, .36, .20, "perfurada"),
    "preto": (.07, .07, .08, "plastico"), "cinza": (.42, .44, .46, "plastico"), "cinza_claro": (.72, .74, .75, "plastico"),
    "branco": (.93, .93, .91, "plastico"), "vermelho": (.78, .07, .07, "plastico"), "azul": (.06, .27, .74, "plastico"),
    "verde": (.06, .50, .20, "plastico"), "amarelo": (.95, .76, .05, "plastico"), "castanho": (.40, .20, .08, "plastico"),
    "laranja": (.95, .40, .08, "plastico"), "xt": (.97, .70, .04, "plastico"), "borne": (.10, .52, .24, "plastico"),
    "resistencia": (.20, .50, .72, "plastico"), "fita": (.90, .91, .92, "plastico"), "ceramica": (.86, .78, .62, "plastico"),
    "condensador": (.10, .14, .33, "plastico"), "lipo": (.10, .11, .13, "plastico"), "tabuleiro": (.80, .82, .84, "plastico"),
    "borracha": (.10, .10, .11, "borracha"), "tubo": (.62, .78, .86, "tubo"), "manga": (.74, .76, .78, "borracha"),
    "metal": (.80, .81, .83, "metal"), "ouro": (.90, .70, .28, "metal"), "latao": (.72, .56, .26, "metal"),
    "blindagem": (.74, .75, .76, "metal"), "acrilico": (.62, .83, .92, "vidro"), "caixa": (.70, .73, .76, "vidro"),
}

COMPS, CABOS = {}, {}
EIXOS = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}


def espelha(p):
    return (p[0], -p[1], p[2])


# ------------------------------------------------------------ componente ----
class Comp:
    """componente num referencial próprio: origem `o`, eixo local x em `x` e local z em `z`.

    espelho=True põe-no a bombordo: tudo o que está em +Y passa para -Y.
    """

    def __init__(self, nome, titulo, nota="", o=(0, 0, 0), x=(1, 0, 0), z=(0, 0, 1), espelho=False):
        self.nome, self.titulo, self.nota, self.espelho = nome, titulo, nota, espelho
        self.o, self.X, self.Z = V(*o), V(*x).normalized(), V(*z).normalized()
        self.Y = self.Z.cross(self.X)
        self.formas, self.portas, self.textos = [], {}, []
        COMPS[nome] = self

    # ---- do referencial próprio para o do barco
    def p(self, q):
        w = (self.o + self.X * q[0] + self.Y * q[1] + self.Z * q[2]).toTuple()
        return espelha(w) if self.espelho else w

    def v(self, q):
        w = (self.X * q[0] + self.Y * q[1] + self.Z * q[2]).toTuple()
        return espelha(w) if self.espelho else w

    # ---- formas; fino=True fica só na página 3D (pinos, riscas, parafusos)
    def caixa(self, sub, x0, x1, y0, y1, z0, z1, cor, r=.4, fino=False):
        dim = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
        self.formas.append(dict(tipo="caixa", sub=sub, cor=cor, fino=fino, r=min(r, .45 * min(dim)), dim=dim,
                                c=self.p(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)),
                                ex=self.v((1, 0, 0)), ez=self.v((0, 0, 1))))
        return self

    def cil(self, sub, p, eixo, d, h, cor, d2=None, fino=False):
        e = EIXOS.get(eixo, eixo) if isinstance(eixo, str) else V(*eixo).normalized().toTuple()
        self.formas.append(dict(tipo="cil", sub=sub, cor=cor, fino=fino, d=d, d2=d if d2 is None else d2, h=h,
                                p=self.p(p), e=self.v(e)))
        return self

    def solido(self, sub, s, cor, fino=False):
        s = s.val() if isinstance(s, cq.Workplane) and s.size() == 1 else s
        s = cq.Compound.makeCompound(s.vals()) if isinstance(s, cq.Workplane) else s
        s = s.moved(cq.Location(cq.Plane(origin=self.o, xDir=self.X, normal=self.Z)))
        self.formas.append(dict(tipo="malha", sub=sub, cor=cor, fino=fino, s=s.mirror("XZ") if self.espelho else s))
        return self

    def texto(self, txt, p, u, n, larg, alt, tinta="ffffff", fundo="222222"):
        """letreiro plano: centro p, direção de leitura u, normal n (só na página 3D)"""
        c, u, n = V(*self.p(p)), V(*self.v(u)), V(*self.v(n))
        self.textos.append(dict(txt=txt, c=c.toTuple(), u=u.toTuple(), v=n.cross(u).toTuple(), larg=larg, alt=alt,
                                tinta=tinta, fundo=fundo))
        return self

    def porta(self, nome, p):
        self.portas[nome] = self.p(p)
        return self


def forma_cq(f):
    """a mesma forma como sólido do CadQuery (STEP, GLB e verificações)"""
    if f["tipo"] == "malha":
        return f["s"]
    if f["tipo"] == "caixa":
        dx, dy, dz = f["dim"]
        return cq.Solid.makeBox(dx, dy, dz, V(-dx / 2, -dy / 2, -dz / 2)).moved(
            cq.Location(cq.Plane(origin=f["c"], xDir=f["ex"], normal=f["ez"])))
    if abs(f["d"] - f["d2"]) < 1e-6:
        return cq.Solid.makeCylinder(f["d"] / 2, f["h"], V(*f["p"]), V(*f["e"]))
    return cq.Solid.makeCone(f["d"] / 2, f["d2"] / 2, f["h"], V(*f["p"]), V(*f["e"]))


# ----------------------------------------------------------------- cabos ----
def arredonda(pontos, raio):
    """troços retos e arcos: ("L", a, b) ou ("A", a, meio, b, raio, centro, eixo, ângulo)"""
    p = [V(*q) for q in pontos]
    comp = [(b - a).Length for a, b in zip(p, p[1:])]
    segs, onde = [], p[0]
    for i in range(1, len(p) - 1):
        a, b = (p[i] - p[i - 1]).normalized(), (p[i + 1] - p[i]).normalized()
        ang = math.acos(max(-1, min(1, a.dot(b))))
        if ang < .01:
            continue
        # cada troço reparte-se pelas suas duas curvas; o primeiro e o último são só de uma
        livre = min(comp[i - 1] * (.98 if i == 1 else .5), comp[i] * (.98 if i == len(p) - 2 else .5))
        t = min(raio * math.tan(ang / 2), livre)
        r = t / math.tan(ang / 2)
        ini, fim = p[i] - a * t, p[i] + b * t
        centro = p[i] + (b - a).normalized() * (r / math.cos(ang / 2))
        meio = centro + (p[i] - centro).normalized() * r
        if (ini - onde).Length > .02:
            segs.append(("L", onde, ini))
        else:
            ini = onde                               # as duas curvas encostam uma à outra
        segs.append(("A", ini, meio, fim, r, centro, a.cross(b).normalized(), ang))
        onde = fim
    if (p[-1] - onde).Length > .02:
        segs.append(("L", onde, p[-1]))
    return segs


def amostra(segs, passo_ang=14.0, passo=None):
    """pontos sobre o eixo do cabo; `passo` (mm) parte também os troços retos"""
    q = [segs[0][1]]
    for s in segs:
        if s[0] == "L":
            n = max(1, math.ceil((s[2] - s[1]).Length / passo)) if passo else 1
            q += [s[1] + (s[2] - s[1]) * (k / n) for k in range(1, n + 1)]
        else:
            _, a, _, _, r, c, e, ang = s
            n = max(2, math.ceil(math.degrees(ang) / passo_ang), math.ceil(ang * r / passo) if passo else 0)
            u = a - c
            w = e.cross(u)
            q += [c + u * math.cos(ang * k / n) + w * math.sin(ang * k / n) for k in range(1, n + 1)]
    return [x.toTuple() for x in q]


class Cabo:
    """um condutor, um cabo ou um tubo. de/para: onde começa e onde acaba, em português corrente"""

    def __init__(self, nome, pontos, d, cor, raio, titulo, de, para, seccao="", folga=0, espelho=False):
        if espelho:
            pontos = [espelha(q) for q in pontos]
        self.nome, self.d, self.cor, self.titulo, self.de, self.para, self.seccao = nome, d, cor, titulo, de, para, seccao
        self.pontos, self.segs, self.folga = pontos, arredonda(pontos, raio), folga
        self.raio = min([s[4] for s in self.segs if s[0] == "A"] or [999])
        self.comprimento = sum((s[2] - s[1]).Length if s[0] == "L" else s[4] * s[7] for s in self.segs)
        CABOS[nome] = self

    def cq(self):
        arestas = [cq.Edge.makeLine(s[1], s[2]) if s[0] == "L" else cq.Edge.makeThreePointArc(s[1], s[2], s[3])
                   for s in self.segs]
        s = self.segs[0]
        t = (s[2] - s[1]) if s[0] == "L" else s[6].cross(s[1] - s[5])
        face = cq.Workplane(cq.Plane(origin=s[1], normal=t.normalized())).circle(self.d / 2)
        return face.sweep(cq.Workplane(cq.Wire.assembleEdges(arestas))).val()


def paralelo(pontos, a, b, cima=(0, 0, 1)):
    """linha de pontos paralela a outra, desviada `a` para o lado e `b` para cima, para juntar
    fios em fita ou em feixe sem que se cruzem nas curvas"""
    p = [V(*q) for q in pontos]
    d = [(y - x).normalized() for x, y in zip(p, p[1:])]
    z = V(*cima)
    if abs(z.dot(d[0])) > .95:
        z = V(1, 0, 0) if abs(d[0].x) < .9 else V(0, 1, 0)
    u = d[0].cross(z).normalized()
    w = u.cross(d[0])
    fora = [p[0] + u * a + w * b]
    for i in range(1, len(p) - 1):
        e = d[i - 1].cross(d[i])
        if e.Length < 1e-4:
            fora.append(p[i] + u * a + w * b)
            continue
        e, ang = e.normalized(), math.acos(max(-1, min(1, d[i - 1].dot(d[i]))))
        des = u * a + w * b                          # desvio antes da curva
        axial = des.dot(e)
        bis = (d[i] - d[i - 1]).normalized()         # para dentro da curva
        dentro = (des - e * axial).dot(e.cross(d[i - 1]))
        fora.append(p[i] + e * axial + bis * (dentro / math.cos(ang / 2)))

        def roda(x):
            return x * math.cos(ang) + e.cross(x) * math.sin(ang) + e * (e.dot(x) * (1 - math.cos(ang)))
        u, w = roda(u), roda(w)
    fora.append(p[-1] + u * a + w * b)
    return [q.toTuple() for q in fora]


# --------------------------------------------------- peças que se repetem ----
def ficha_xt(c, tam, macho=True, femea=True, cores=("vermelho", "preto"), verde=False):
    """par de fichas XT ao longo de x, com o plano de encaixe em x = 0 (fêmea atrás, macho à frente).
    tam: (largura, altura, entre contactos, comprimento de cada metade)"""
    w, h, e, L = tam
    if femea:
        c.caixa("ficha fêmea", -L, 0, -w / 2, w / 2, -h / 2, h / 2, "xt", r=1.4)
        for k in range(3):
            x = -L + 2.2 + 2.4 * k
            c.caixa("ficha fêmea", x, x + 1.1, -w / 2 - .5, w / 2 + .5, -h / 2 - .5, h / 2 + .5, "xt", r=.5, fino=True)
        if verde:
            c.caixa("ficha fêmea", -3.2, -.6, -w / 2 - .25, w / 2 + .25, -h / 2 - .25, h / 2 + .25, "verde", r=.6, fino=True)
    if macho:
        c.caixa("ficha macho", .3, L - 1, -w / 2, w / 2, -h / 2, h / 2, "xt", r=1.4)
        for k in range(3):
            x = L - 4.4 - 2.4 * k
            c.caixa("ficha macho", x, x + 1.1, -w / 2 - .5, w / 2 + .5, -h / 2 - .5, h / 2 + .5, "xt", r=.5, fino=True)
    dm = h * .62
    for s, cor in zip((1, -1), cores):
        if femea:
            c.cil("mangas", (-L - 8, s * e / 2, 0), "x", dm, 8.4, cor)
            c.porta("f+" if s > 0 else "f-", (-L - 7, s * e / 2, 0))
        if macho:
            c.cil("mangas", (L - 1.4, s * e / 2, 0), "x", dm, 8.4, cor)
            c.porta("m+" if s > 0 else "m-", (L + 6, s * e / 2, 0))


XT90 = (21.2, 10.5, 11.0, 22.0)
XT60 = (15.8, 8.0, 7.2, 16.0)


def lipo(c, comp, larg, alt, texto, faixa, tinta="1a1a1a"):
    """bateria deitada: x de 0 a comp, y e z a partir do canto; os cabos saem em x = 0"""
    c.caixa("células", 0, comp, 0, larg, 0, alt, "lipo", r=3)
    c.caixa("topo dos cabos", -1.2, 1.5, larg * .18, larg * .82, alt * .18, alt * .82, "preto", r=.5)
    c.texto(texto, (comp / 2, larg / 2, alt + .06), (-1, 0, 0), (0, 0, 1), comp * .8, larg * .62, tinta, faixa)


def fusivel_linha(c, amp, cor):
    """porta-fusíveis em linha ao longo de x (0 a 38), fusível de lâmina por cima"""
    c.caixa("porta-fusíveis", 2, 36, -6, 6, 0, 11, "preto", r=1)
    c.caixa("fusível de lâmina", 9.4, 28.6, -2.6, 2.6, 9, 19, cor, r=.8)
    c.texto("%d" % amp, (19, 0, 19.06), (-1, 0, 0), (0, 0, 1), 8, 4.4, "ffffff", "".join("%02x" % round(255 * v) for v in COR[cor][:3]))
    for x, e, n in ((0, "x", "a"), (38, "-x", "b")):
        c.cil("mangas", (x, 0, 5.5), e, 6, 2.6, "preto")
        c.porta(n, (x + (1 if n == "a" else -1), 0, 5.5))


RISCAS = {"10 kΩ": ("castanho", "preto", "preto", "vermelho", "castanho"),
          "2 kΩ": ("vermelho", "preto", "preto", "castanho", "castanho")}


def resistencia(c, sub, p, eixo, valor, pe=None, passo=12.7):
    """resistência de 1/4 W e 1 %, com as riscas do valor; pe = altura da placa por baixo (ou None)"""
    e, q = V(*EIXOS[eixo]), V(*p)
    c.cil(sub, (q - e * 3.15).toTuple(), eixo, 2.2, 6.3, "resistencia")
    for s in (-1, 1):
        c.cil(sub, (q + e * (s * 2.75 - .55)).toTuple(), eixo, 2.6, 1.1, "resistencia", fino=True)
    for x, cor in zip((-2.75, -1.45, -.35, .75, 2.75), RISCAS[valor]):
        c.cil(sub, (q + e * (x - .3)).toTuple(), eixo, 2.68 if abs(x) > 2 else 2.28, .6, cor, fino=True)
    for s in (-1, 1):
        ponta = q + e * (s * passo / 2)
        c.cil(sub, (q + e * (s * 3.15)).toTuple(), (e * s).toTuple(), .6, passo / 2 - 3.15, "metal", fino=True)
        if pe is not None:
            c.cil(sub, (ponta.x, ponta.y, pe), "z", .6, ponta.z - pe + .3, "metal", fino=True)


def borne(c, sub, x, y0, n, passo, z, cor="borne", prof=8.0, alt=9.0, lado=1, nomes=None):
    """bloco de n bornes de parafuso em fila ao longo de y; os fios entram pela face virada para x*lado"""
    larg = n * passo + .5
    c.caixa(sub, x, x + prof, y0 - larg / 2, y0 + larg / 2, z, z + alt, cor, r=.5)
    for k in range(n):
        y = y0 + (k - (n - 1) / 2) * passo
        c.cil(sub, (x + prof / 2 - lado * .8, y, z + alt - .3), "z", passo * .68, .45, "metal", fino=True)
        c.caixa(sub, x + prof / 2 - lado * .8 - passo * .3, x + prof / 2 - lado * .8 + passo * .3, y - .22, y + .22,
                z + alt + .1, z + alt + .2, "preto", r=0, fino=True)
        xf = x + prof if lado > 0 else x
        c.caixa(sub, xf - .1, xf + .1, y - passo * .32, y + passo * .32, z + 1.6, z + 5, "preto", r=0, fino=True)
        c.porta(nomes[k] if nomes else "%s%d" % (sub, k + 1), (xf - lado * 1.5, y, z + 3.3))


def pinos(c, sub, x0, y0, nx, ny, z, alt=6.0, base=2.5, passo=2.54, cor_base="preto"):
    """régua de pinos macho com base de plástico"""
    c.caixa(sub, x0 - passo / 2, x0 + (nx - .5) * passo, y0 - passo / 2, y0 + (ny - .5) * passo, z, z + base, cor_base, r=.25)
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * passo, y0 + j * passo
            c.caixa(sub, x - .32, x + .32, y - .32, y + .32, z + base, z + base + alt, "ouro", r=0, fino=True)


def dupont(c, sub, x, y, z, cor="preto", h=14.0):
    """uma ficha Dupont fêmea enfiada num pino vertical; o fio sai por cima"""
    c.caixa(sub, x - 1.22, x + 1.22, y - 1.22, y + 1.22, z, z + h, cor, r=.2)
    c.porta(sub, (x, y, z + h - 1))


def ficha_usb_a(c):
    """ficha USB-A ao longo de x: entra na porta em x < 0, o cabo sai em x = 28"""
    c.caixa("ficha USB-A", -11, 0, -6, 6, -2.25, 2.25, "metal", r=.3)
    c.caixa("ficha USB-A", 0, 20, -7.8, 7.8, -4, 4, "preto", r=1.5)
    c.cil("ficha USB-A", (20, 0, 0), "x", 6.4, 7, "preto", d2=4.2)
    c.porta("cabo", (25, 0, 0))


def ficha_micro(c):
    """ficha micro-USB ao longo de x, a mesma ideia"""
    c.caixa("ficha micro-USB", -5, 0, -3.4, 3.4, -.9, .9, "metal", r=.3)
    c.caixa("ficha micro-USB", 0, 15, -5.2, 5.2, -3.2, 3.2, "preto", r=1.2)
    c.cil("ficha micro-USB", (15, 0, 0), "x", 5.6, 6.5, "preto", d2=4)
    c.porta("cabo", (19, 0, 0))


def parafuso(c, p, eixo="z", d=5.4, h=1.6, sub="parafusos", cor="metal"):
    c.cil(sub, p, eixo, d, h, cor, fino=True)


def espacadores(c, pontos, z0, z1, d=5.0, cor="branco"):
    for x, y in pontos:
        c.cil("espaçadores", (x, y, z0), "z", d, z1 - z0, cor)


# --------------------------------------------------------------- placas ----
def raspberry_pi_4(c):
    """placa 85 x 56; x a partir da ponta do cartão, y a partir do lado do USB-C, z = 0 no topo da placa"""
    c.caixa("placa", 0, 85, 0, 56, -1.4, 0, "pcb_verde", r=.3)
    for x in (3.5, 61.5):
        for y in (3.5, 52.5):
            c.cil("placa", (x, y, -1.45), "z", 6, 1.5, "ouro", fino=True)
            parafuso(c, (x, y, 0))
    pinos(c, "pinos GPIO", 8.37, 51.23, 20, 2, 0)
    c.caixa("processador", 21.8, 36.8, 25, 40, 0, 2.4, "blindagem", r=.5)
    c.caixa("memória", 39.5, 49.5, 25.5, 40, 0, 1.2, "preto", r=.1)
    c.caixa("Wi-Fi", 6.5, 18.5, 37, 47, 0, 1.6, "blindagem", r=.3)
    c.caixa("circuitos", 57, 63.5, 29, 35.5, 0, 1, "preto", r=.1)
    c.caixa("circuitos", 53.5, 61.5, 40, 48, 0, 1, "preto", r=.1)
    c.caixa("circuitos", 8, 13, 13, 18, 0, 1, "preto", r=.1)
    c.caixa("USB-C (livre)", 6.7, 15.7, -1.2, 6.2, 0, 3.2, "metal", r=1.2)
    for x in (26, 39.5):
        c.caixa("micro-HDMI", x - 3.4, x + 3.4, -1.2, 5.6, 0, 3, "metal", r=.5)
    c.caixa("ligador da câmara", 45.1, 47.9, 1, 22, 0, 5.5, "preto", r=.2)
    c.caixa("ligador da câmara", 45.4, 47.6, 1.4, 21.6, 5.5, 6.3, "branco", r=.1, fino=True)
    c.caixa("ligador do ecrã", 2.2, 5, 17, 38, 0, 5.5, "preto", r=.2)
    c.caixa("tomada de áudio", 50.6, 57.4, 0, 12, 0, 6, "preto", r=.4)
    c.cil("tomada de áudio", (54, 0, 3), "-y", 6, 2.4, "preto")
    for y, cor in ((27, "azul"), (9, "preto")):
        c.caixa("portas USB", 70.2, 87.6, y - 7.4, y + 7.4, 0, 16, "metal", r=.4)
        for z in (4.6, 11.6):
            c.caixa("portas USB", 87.4, 87.7, y - 6.2, y + 6.2, z - 2.4, z + 2.4, "preto", r=0, fino=True)
            c.caixa("portas USB", 87.5, 87.8, y - 5.4, y + 5.4, z + .4, z + 1.6, cor, r=0, fino=True)
        c.porta("usb%s" % ("3" if y > 20 else "2"), (87.6, y, 4.6))
    c.caixa("Ethernet", 66, 87.2, 37.9, 53.7, 0, 13.5, "metal", r=.4)
    c.caixa("Ethernet", 87.1, 87.4, 40, 51.6, 2, 11, "preto", r=0, fino=True)
    c.texto("Raspberry Pi 4", (18.5, 21, .05), (0, 1, 0), (0, 0, 1), 26, 4, "ffffff", "0d542b")

    def pino(n):
        col, par = (n - 1) // 2, n % 2 == 0
        return (8.37 + 2.54 * col, 53.77 if par else 51.23, 0)
    c.pino = pino


def esp32_devkit(c):
    """placa 55 x 28 em suportes fêmea; x ao comprido, o USB está em x = 0; z = 0 no topo da placa"""
    c.caixa("placa", 0, 55, -14, 14, -1.6, 0, "pcb_preta", r=.6)
    for y in (-12.7, 12.7):
        c.caixa("suportes fêmea", 7.5, 47.5, y - 1.25, y + 1.25, -10.1, -1.6, "preto", r=.2)
        for k in range(15):
            c.caixa("pinos", 9.4 + 2.54 * k, 10 + 2.54 * k, y - .3, y + .3, 0, .9, "ouro", r=0, fino=True)
    c.caixa("módulo ESP32", 27.5, 55, -9, 9, 0, .8, "pcb_preta", r=.1)
    c.caixa("módulo ESP32", 29, 46.8, -8, 8, .8, 3.1, "blindagem", r=.5)
    c.texto("ESP32", (38, 0, 3.16), (1, 0, 0), (0, 0, 1), 12, 4.6, "33383c", "bcbec0")
    for k in range(5):                                   # antena impressa
        c.caixa("módulo ESP32", 48.4 + 1.2 * k, 48.9 + 1.2 * k, -7, 7, .8, .9, "ouro", r=0, fino=True)
    c.caixa("USB", -1, 5, -3.8, 3.8, 0, 2.9, "metal", r=.6)
    for y in (-9, 9):
        c.caixa("botões", 2, 6, y - 2, y + 2, 0, 1.6, "metal", r=.2)
        c.cil("botões", (4, y, 1.6), "z", 2, .5, "preto", fino=True)
    c.caixa("circuitos", 10.5, 16.5, -5, 1, 0, 1.4, "preto", r=.1)
    c.caixa("circuitos", 19.5, 25.5, -3.4, 3.2, 0, 1.6, "preto", r=.1)
    c.porta("usb", (-1, 0, 1.5))


def lora32(c):
    """placa de rádio 64,5 x 27: x ao comprido (USB em x = 0, SMA na outra ponta), y na altura, z para fora"""
    c.caixa("placa", 0, 64.5, 0, 27, -1.6, 0, "pcb_preta", r=.6)
    c.caixa("ecrã", 9, 36, 6, 21, 0, 2.6, "preto", r=.3)
    c.caixa("ecrã", 11.5, 34, 8.6, 19.6, 2.6, 2.75, "azul", r=0, fino=True)
    c.texto("SAILSAFE\nLoRa 868 MHz", (22.7, 14.1, 2.8), (-1, 0, 0), (0, 0, 1), 21, 9.6, "bfe6ff", "0a1830")
    c.caixa("módulo de rádio", 40, 56, 5.5, 21.5, 0, 2.2, "blindagem", r=.4)
    c.caixa("USB", -.8, 5, 9.9, 17.1, 0, 2.9, "metal", r=.6)
    c.caixa("antena SMA", 60.5, 65, 10, 17, -1.6, 4.4, "ouro", r=.3)
    c.cil("antena SMA", (65, 13.5, 1.4), "x", 6.2, 8, "ouro")
    for y in (1.3, 25.7):
        for k in range(18):
            c.cil("furos", (8 + 2.54 * k, y, -.02), "z", 1.7, .06, "ouro", fino=True)
    c.porta("usb", (-.8, 13.5, 1.5))
    c.porta("sma", (73, 13.5, 1.4))


def conversor_5v(c):
    """conversor DC-DC 65 x 35 x 20 ao longo de x: entrada em x = 65, saída em x = 0"""
    c.caixa("placa", 0, 65, 0, 35, -1.6, 0, "pcb_azul", r=.4)
    c.cil("bobina", (33, 17.5, 0), "z", 21, 11, "ceramica")
    c.cil("bobina", (33, 17.5, 11), "z", 9, .2, "preto", fino=True)
    for k in range(18):                                  # espiras de cobre
        a = 2 * math.pi * k / 18
        c.cil("bobina", (33 + 9.8 * math.cos(a), 17.5 + 9.8 * math.sin(a), -.1), "z", 1.7, 11.3, "latao", fino=True)
    for x in (14.5, 52):
        c.cil("condensadores", (x, 9.5, 0), "z", 10, 14, "condensador")
        c.cil("condensadores", (x, 9.5, 14), "z", 9.2, .3, "metal", fino=True)
    c.caixa("circuito", 11, 21, 19, 29, 0, 4.4, "preto", r=.3)
    c.caixa("circuito", 11, 21, 29, 30.5, 0, 9, "metal", r=.2)
    c.caixa("afinação", 47, 56.5, 24, 29, 0, 10, "azul", r=.4)
    c.cil("afinação", (49.2, 26.5, 10), "z", 2.4, .6, "latao", fino=True)
    for x, n in ((3, "saída"), (62, "entrada")):
        for y, s in ((6, "-"), (29, "+")):
            c.cil(n, (x, y, 0), "z", 5, .5, "metal")
            c.cil(n, (x, y, .5), "z", 3.4, 1.6, "metal", d2=2)
            c.porta(("in" if x > 30 else "out") + s, (x, y, 1.2))
    c.texto("5,1 V", (33, 3.2, .05), (1, 0, 0), (0, 0, 1), 12, 4, "ffffff", "0f3073")


def ads1015(c):
    """placa 25 x 18 em pé sobre a régua de pinos ao longo de y"""
    c.caixa("placa", 0, 18, -12.7, 12.7, -1.6, 0, "pcb_azul", r=.4)
    c.caixa("conversor", 6.5, 10, -1.5, 1.5, 0, 1.1, "preto", r=.1)
    c.caixa("pinos", 14.7, 17.2, -12.7, 12.7, -4.1, -1.6, "preto", r=.2)
    for k in range(10):
        y = (k - 4.5) * 2.54
        c.caixa("pinos", 15.6, 16.3, y - .3, y + .3, -6, 1, "ouro", r=0, fino=True)
    c.texto("ADS1015", (3.6, 0, .05), (0, 1, 0), (0, 0, 1), 15, 3.2, "ffffff", "0f3073")


def bno055(c):
    """placa 20 x 27, z = 0 no topo; os 4 fios soldam-se ao bordo de y = 27"""
    c.caixa("placa", 0, 20, 0, 27, -1.6, 0, "pcb_roxa", r=.4)
    c.caixa("sensor", 7.4, 12.6, 9, 12.8, 0, 1.1, "blindagem", r=.1)
    c.caixa("circuitos", 4, 8, 17, 20.4, 0, 1, "preto", r=.1)
    for k in range(4):
        c.cil("pinos", (6.2 + 2.54 * k, 25, -1.9), "z", 1.9, 2.2, "metal", fino=True)
        c.porta("p%d" % (k + 1), (6.2 + 2.54 * k, 25, -1.7))
    c.texto("BNO055", (14.3, 14.5, .05), (0, 1, 0), (0, 0, 1), 13, 3, "ffffff", "45216b")


def gps_neo8m(c):
    """placa 25 x 25 com antena de cerâmica, z = 0 no topo da placa; ligador de 4 fios em x = 25"""
    c.caixa("placa", 0, 25, 0, 25, -1.6, 0, "pcb_azul", r=.4)
    c.caixa("antena de cerâmica", 2, 20, 3.5, 21.5, 0, 4, "ceramica", r=.3)
    c.caixa("antena de cerâmica", 4.5, 17.5, 6, 19, 4, 4.15, "metal", r=0, fino=True)
    c.cil("antena de cerâmica", (11, 12.5, 4.1), "z", 1.8, .5, "metal", fino=True)
    c.caixa("ligador", 20.6, 24.6, 13.8, 24.2, 0, 4.2, "branco", r=.3)
    for k in range(4):
        c.porta("p%d" % (k + 1), (23.6, 15.2 + 2.54 * k, 2.1))


def modulo_mosfet(c):
    """módulo LR7843 30 x 18 com optoacoplador: sinal em x = 0, carga em x = 30"""
    c.caixa("placa", 0, 30, 0, 18, -1.6, 0, "pcb_azul", r=.4)
    for x0, ys, nomes, lado in ((0, (6.46, 11.54), ("sinal", "gnd sinal"), -1), (22, (3.92, 9, 14.08), ("+", "carga", "-"), 1)):
        c.caixa("bornes", x0, x0 + 8, ys[0] - 2.8, ys[-1] + 2.8, 0, 9, "borne", r=.5)
        for y, n in zip(ys, nomes):
            c.cil("bornes", (x0 + 4, y, 8.8), "z", 3.4, .4, "metal", fino=True)
            c.caixa("bornes", x0 + 3, x0 + 5, y - .3, y + .3, 9.15, 9.25, "preto", r=0, fino=True)
            xf = x0 + 8 if lado > 0 else x0
            c.caixa("bornes", xf - .1, xf + .1, y - 1.6, y + 1.6, 1.4, 5.2, "preto", r=0, fino=True)
            c.porta(n, (xf - lado * 1.5, y, 3.3))
    c.caixa("optoacoplador", 9.6, 14.2, 2.4, 8.9, 0, 3.4, "branco", r=.2)
    c.caixa("transístor", 14.8, 21, 9.5, 16, 0, 2.3, "preto", r=.2)
    c.caixa("transístor", 13.2, 14.8, 9.8, 15.7, 0, .9, "metal", r=.1, fino=True)
    for y in (11, 13.2):
        c.caixa("circuitos", 9.6, 11.6, y, y + 1.2, 0, .6, "preto", r=0, fino=True)


def rele_80a(c):
    """relé 28 x 28 x 25: terminais para z < 0, com terminais isolados enfiados; corpo para z > 0"""
    c.caixa("corpo", -14, 14, -14, 14, 0, 25, "preto", r=1.2)
    for a, b, y0, y1 in ((-15, 15, 14, 14.9), (14, 15, -14, 14.9), (-15, -14, -14, 14.9)):
        c.caixa("cinta", a, b, y0, y1, 16, 21, "branco", r=.2)
    c.texto("RELÉ\n12 V 80 A", (0, 14.06, 8.2), (0, 0, 1), (0, 1, 0), 14.6, 9, "f4f4f4", "1c1c1e")
    for nome, x, y, ao_alto, forte in (("30", 0, 9, False, True), ("87", 0, -9, False, True), ("86", 9, 0, True, False),
                                       ("85", -9, 0, True, False)):
        lg, h, comp = (9.5, 1.2, 17.5) if forte else (6.3, .8, 14)
        a, b = (h, lg) if ao_alto else (lg, h)
        c.caixa("terminais", x - a / 2, x + a / 2, y - b / 2, y + b / 2, -11, 0, "metal", r=0)
        a, b = (4, 7.6) if ao_alto else (11, 5.4)
        c.caixa("terminais isolados", x - a / 2, x + a / 2, y - b / 2, y + b / 2, -comp, -2.4, "vermelho" if nome != "85" else "azul", r=1)
        c.porta(nome, (x, y, -comp + 1))
    c.caixa("87a, sem ligação", -3.4, 3.4, -.4, .4, -9, 0, "metal", r=0)
    c.caixa("87a, sem ligação", -4.2, 4.2, -1.4, 1.4, -11.5, -1, "branco", r=.6)


def esc_40a(c):
    """ESC 69 x 33 x 9: motor em x = 0, bateria, água e sinal em x = 69; y ao longo dos 33"""
    c.caixa("corpo", 0, 69, 0, 33, 0, 9, "preto", r=1.6)
    for k in range(9):
        c.caixa("corpo", 6 + 2.1 * k, 7 + 2.1 * k, 3, 30, 9, 9.7, "preto", r=.2, fino=True)
    c.texto("ESC 40 A · 3S\narrefecido a água", (45, 16.5, 9.07), (-1, 0, 0), (0, 0, 1), 34, 17, "ffffff", "8f1d1d")
    for y, n in ((7, "A"), (17, "B"), (27, "C")):
        c.cil("saídas do motor", (0, y, 4.5), "-x", 5, 1.6, "preto")
        c.porta(n, (.5, y, 4.5))
    for y, n in ((5, "+"), (14, "-")):
        c.cil("entradas da bateria", (69, y, 4.5), "x", 6, 1.6, "preto")
        c.porta(n, (68.5, y, 4.5))
    for y, n in ((23, "água entra"), (31, "água sai")):
        c.cil("bicos de água", (68.5, y, 4.5), "x", 3.6, 9, "latao")
        for x in (72.4, 74.8):
            c.cil("bicos de água", (x, y, 4.5), "x", 3.6, 1.8, "latao", d2=4.4, fino=True)
        c.porta(n, (70.5, y, 4.5))
    c.porta("sinal", (64, 3, 8.5))
