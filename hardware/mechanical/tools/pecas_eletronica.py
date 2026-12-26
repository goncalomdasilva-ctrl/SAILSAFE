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
    "aluminio": (.66, .68, .70, "metal"), "roxo": (.36, .16, .62, "plastico"), "latao_novo": (.83, .62, .24, "metal"),
    "wago": (.80, .84, .86, "vidro"), "salmao": (.90, .62, .50, "plastico"), "prata": (.80, .78, .73, "metal"),
    "etiqueta": (.95, .95, .94, "plastico"), "azul_esc": (.05, .38, .70, "plastico"),
    "metal": (.80, .81, .83, "metal"), "ouro": (.90, .70, .28, "metal"), "latao": (.72, .56, .26, "metal"),
    "blindagem": (.74, .75, .76, "metal"), "acrilico": (.62, .83, .92, "vidro"), "caixa": (.70, .71, .73, "plastico"),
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


def borne(c, sub, x, y0, n, passo, z, cor="borne", prof=8.0, alt=10.0, lado=1, nomes=None, grupo=3):
    """bornes de parafuso em fila ao longo de y, em blocos de `grupo` encostados; os fios entram pela face virada para x*lado"""
    ys = [y0 + (k - (n - 1) / 2) * passo for k in range(n)]
    for k in range(0, n, grupo):
        g = ys[k:k + grupo]
        c.caixa(sub, x, x + prof, g[0] - passo / 2 + .08, g[-1] + passo / 2 - .08, z, z + alt, cor, r=.5)
    for k, y in enumerate(ys):
        xp = x + prof / 2 - lado * .8
        c.cil(sub, (xp, y, z + alt - .3), "z", passo * .7, .45, "metal", fino=True)
        c.caixa(sub, xp - passo * .3, xp + passo * .3, y - .3, y + .3, z + alt + .1, z + alt + .2, "preto", r=0, fino=True)
        xf = x + prof if lado > 0 else x
        c.caixa(sub, xf - .1, xf + .1, y - passo * .32, y + passo * .32, z + 1.4, z + 5.2, "preto", r=0, fino=True)
        c.porta(nomes[k] if nomes else "%s%d" % (sub, k + 1), (xf - lado * 1.5, y, z + 3.3))


def wago3(c, sub, x, y, z):
    """ligador WAGO 221 de 3 fios, 18,6 x 18,8 x 8,3: os fios entram por +x, as patilhas estão por cima"""
    c.caixa(sub, x, x + 18.6, y - 9.4, y + 9.4, z, z + 6.6, "wago", r=.6)
    c.caixa(sub, x + 5, x + 14, y - 8.6, y + 8.6, z + 1.2, z + 2.4, "latao", r=.2, fino=True)
    for k in range(3):
        yk = y + (k - 1) * 5.6
        c.caixa(sub, x + 1.6, x + 15.6, yk - 2.5, yk + 2.5, z + 6.7, z + 8.3, "laranja", r=.5)
        c.caixa(sub, x + 18.5, x + 18.7, yk - 1.7, yk + 1.7, z + 1.8, z + 5.2, "preto", r=0, fino=True)
        c.porta("%s%d" % (sub, k + 1), (x + 17.4, yk, z + 3.5))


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


def ficha_usb_c(c):
    """ficha USB-C ao longo de x, com o corpo mais comprido dos cabos correntes"""
    c.caixa("ficha USB-C", -6, 0, -4.15, 4.15, -1.2, 1.2, "metal", r=1.1)
    c.caixa("ficha USB-C", 0, 17, -5.6, 5.6, -3.1, 3.1, "preto", r=1.6)
    c.cil("ficha USB-C", (17, 0, 0), "x", 5.6, 7, "preto", d2=4)
    c.porta("cabo", (21, 0, 0))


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
    c.caixa("USB-C", -1, 6.4, -4.5, 4.5, 0, 3.2, "metal", r=1.3)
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
    """conversor fechado de 63 x 30 x 20, em alumínio com frisos: saída em x = 0, entrada em x = 63"""
    c.caixa("corpo", 2.5, 60.5, .8, 29.2, 0, 19.4, "aluminio", r=1.2)
    for k in range(5):                                   # frisos dos lados
        for y in (.55, 29.05):
            c.caixa("frisos", 2.6, 60.4, y - .3, y + .7, 2.2 + 3.4 * k, 4 + 3.4 * k, "aluminio", r=.3, fino=True)
    for x in (0, 60):
        c.caixa("tampas", x, x + 3, 0, 30, 0, 20, "preto", r=1)
        for y in (3, 27):
            c.cil("parafusos", (x + (0 if x < 30 else 3), y, 10), "-x" if x < 30 else "x", 4, .4, "metal", fino=True)
    c.texto("DC-DC CONVERTER", (31.5, 25.2, 19.5), (1, 0, 0), (0, 0, 1), 50, 5.2, "ffffff", "17181a")
    c.texto("Input 8-32V   Output 5V 5A\nred + black - / yellow + black -", (31.5, 13.4, 19.5), (1, 0, 0), (0, 0, 1), 54, 17, "1c1d1f", "eceded")
    for x, n, cor in ((0, "out", "amarelo"), (63, "in", "vermelho")):
        for y, s, co in ((10.5, "-", "preto"), (19.5, "+", cor)):
            c.cil("saída dos fios", (x, y, 10), "-x" if x < 30 else "x", 4.6, 1.6, "preto")
            c.porta(n + s, (x + (.5 if x < 30 else -.5), y, 10))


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
    """placa 20 x 27, z = 0 no topo; os 4 fios soldam-se por cima, no bordo de y = 27"""
    c.caixa("placa", 0, 20, 0, 27, -1.6, 0, "pcb_roxa", r=.4)
    c.caixa("sensor", 7.4, 12.6, 9, 12.8, 0, 1.1, "blindagem", r=.1)
    c.caixa("circuitos", 4, 8, 17, 20.4, 0, 1, "preto", r=.1)
    for k in range(4):
        c.cil("pinos", (6.2 + 2.54 * k, 25, -.1), "z", 1.9, .7, "metal")
        c.porta("p%d" % (k + 1), (6.2 + 2.54 * k, 25, .5))
    c.texto("BNO055", (14.3, 14.5, .05), (0, 1, 0), (0, 0, 1), 13, 3, "ffffff", "45216b")


def gps_neo8m(c):
    """placa GY-GPSU3-NEO de 36 x 25, z = 0 no topo: os 4 fios saem em x = 0, a antena liga em x = 36"""
    c.caixa("placa", 0, 36, 0, 25, -1.6, 0, "pcb_azul", r=.4)
    for x in (3, 33):
        for y in (3, 22):
            c.cil("placa", (x, y, -.02), "z", 4.6, .06, "metal", fino=True)
    c.caixa("recetor", 14.6, 27, 4.6, 20.6, 0, 2.4, "latao", r=.2)
    c.caixa("recetor", 15.1, 26.5, 5.1, 20.1, 2.35, 2.45, "blindagem", r=0, fino=True)
    c.texto("u-blox NEO-M8N", (20.8, 12.6, 2.52), (0, 1, 0), (0, 0, 1), 14.4, 10.6, "20242a", "f1f1ee")
    c.cil("circuitos", (9.4, 3.6, 0), "z", 4.8, 2.2, "metal")
    c.caixa("circuitos", 18.6, 23.8, 1, 3.6, 0, 1.6, "preto", r=.1)
    c.caixa("circuitos", 13.4, 16.6, 1.2, 2.8, 0, 1.4, "laranja", r=.1, fino=True)
    for k in range(5):
        c.caixa("circuitos", 6, 7.6, 8.4 + 2.5 * k, 9.6 + 2.5 * k, 0, .8, "preto" if k % 2 else "ceramica", r=0, fino=True)
    for y in (8.6, 11, 13.4):
        c.caixa("contactos", 31.4, 35.8, y - .8, y + .8, 0, .08, "ouro", r=0, fino=True)
    c.caixa("ficha da antena", 30.6, 33.6, 16, 19, 0, 1.2, "ouro", r=.2)
    c.caixa("ligador", 0, 2.6, 7.3, 17.7, 0, 2.5, "preto", r=.2)
    c.caixa("ligador", -9.6, -.2, 7.3, 17.7, .1, 2.6, "preto", r=.2)
    for k, n in enumerate(("VCC", "RX", "TX", "GND")):
        c.porta(n, (-8.6, 8.7 + 2.54 * k, 1.35))
    c.porta("antena", (32.1, 17.5, 1))


def antena_gps(c):
    """antena de cerâmica em placa de 28 x 28, centrada na origem, com o cabo a sair por baixo em -y"""
    c.caixa("placa", -14, 14, -14, 14, 0, 1.2, "pcb_verde", r=.4)
    c.caixa("cerâmica", -12.5, 12.5, -12.5, 12.5, 1.2, 5.2, "salmao", r=1.4)
    c.caixa("contacto", -10.5, 10.5, -10.5, 10.5, 5.2, 5.32, "prata", r=0, fino=True)
    c.cil("contacto", (1, 1, 5.3), "z", 3, .7, "metal", fino=True)
    c.texto("MP510 GPS", (0, -6.4, 5.36), (1, 0, 0), (0, 0, 1), 12, 2.6, "8a867e", "ccc7ba")
    c.porta("cabo", (0, -13.6, .6))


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


def esc_40a(c, etiqueta=True):
    """ZTW Shark G2 40 A, 69 x 33 x 9: motor em x = 0, bateria em x = 69; y ao longo dos 33.
    Um bico de água em cada ponta, os dois do lado do positivo (y = 0)."""
    c.caixa("corpo", 0, 69, 0, 33, 0, 9, "preto", r=2.4)
    for x in (4.5, 60):
        c.caixa("corpo", x, x + 4.5, .8, 32.2, .4, 9.25, "preto", r=1.6, fino=True)      # a manga aperta nas pontas
    if etiqueta:
        c.texto("SHARK G2", (34.5, 9.6, 9.08), (-1, 0, 0), (0, 0, 1), 42, 12.4, "0d5fae", "f0f2f3")
        c.texto("40A  SBEC 5V 4A\n2-4S LiPo   CE   RoHS", (34.5, 21.6, 9.08), (-1, 0, 0), (0, 0, 1), 42, 11.6, "ffffff", "0d5fae")
    for y, n in ((9.5, "A"), (18, "B"), (26.5, "C")):
        c.cil("saídas do motor", (0, y, 4.5), "-x", 5.2, 1.6, "preto")
        c.porta(n, (.5, y, 4.5))
    for y, n in ((8.6, "+"), (28.6, "-")):
        c.cil("entradas da bateria", (69, y, 4.5), "x", 6, 1.6, "preto")
        c.porta(n, (68.5, y, 4.5))
    for y in (15.6, 23.2):
        c.cil("condensadores", (68, y, 4.7), "x", 7.2, 11, "preto")
        c.cil("condensadores", (75.2, y, 4.7), "x", 7.3, 1.1, "amarelo", fino=True)
        c.cil("condensadores", (78.9, y, 4.7), "x", 6.4, .25, "metal", fino=True)
    for x, e, n in ((.5, "-x", "água motor"), (68.5, "x", "água bateria")):
        s = 1 if e == "x" else -1
        c.cil("bicos de água", (x, 2.9, 4.5), e, 3.6, 9.4, "metal")
        for k in (3.2, 5.6, 8):
            c.cil("bicos de água", (x + s * k, 2.9, 4.5), e, 4.5, 1.5, "metal", d2=3.7, fino=True)
        c.porta(n, (x + s * 2, 2.9, 4.5))
    c.porta("sinal", (68.4, 19.4, 9.2))
