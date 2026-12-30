"""Rota pedida no telemovel: os pontos por ordem e, no fim, a volta por eles.

-------------------------------------------------------------------------
PORQUE E QUE VOLTA PELOS MESMOS PONTOS

O caminho ja feito e a unica agua que se sabe que e agua. Voltar a direito do
ultimo ponto podia cortar por terra, e o barco nao tem nada que a veja: a
camara grava, nao entra no controlo.

O CAMINHO E SO UM NUMERO

Com n pontos, o caminho completo tem sempre 2n paragens:

    P1 P2 ... Pn   Pn-1 ... P1   CASA
    0  1      n-1  n             2n-1

`step` diz para qual delas o barco vai. Chega para o telemovel desenhar onde
ele esta na rota, e cabe num byte da mensagem de radio. "Voltar ja" a meio da
ida e saltar para a paragem simetrica.

INTERROMPER NAO APAGA

Um corte a meio deixa a missao onde estava. Comecar outra vez a MESMA rota
continua dali, em vez de mandar o barco ao ponto 1 pelo meio do lago. Nada
continua sozinho: e sempre uma ordem de uma pessoa.
-------------------------------------------------------------------------
"""

import binascii
import struct
from collections import namedtuple

from control.navigation import WaypointNav, haversine_m

MAX_POINTS = 30

# Ate ao ensaio de alcance do radio na rua. Fora do radio o barco corta e fica
# a deriva, portanto um ponto longe de mais e um barco perdido.
MAX_FROM_HOME_M = 300.0

START, RETURN, STOP = 1, 2, 3          # enum Ordem em software/radio/corte.h

# enum Resposta em software/radio/corte.h
R_ACEITE = 1
R_SEM_ROTA = 2
R_SEM_RUMO = 3
R_RELES = 4
R_SEM_ESP32 = 5
R_SEM_GPS = 6
R_SEM_CASA = 7
R_LONGE = 8
R_TRAVA = 9
R_A_NAVEGAR = 10

TEXTO = {
    R_ACEITE: "aceite",
    R_SEM_ROTA: "nao ha rota, ou nao e esta",
    R_SEM_RUMO: "sem rumo medido, so em simulacao (--sim)",
    R_RELES: "motores sem corrente",
    R_SEM_ESP32: "sem ligacao ao ESP32 dos motores",
    R_SEM_GPS: "sem GPS recente",
    R_SEM_CASA: "ponto de regresso por gravar",
    R_LONGE: "ha pontos longe de mais",
    R_TRAVA: "a trava do ESP32 nao confirmou abertura",
    R_A_NAVEGAR: "ja vai a caminho",
}

Route = namedtuple("Route", "id points comes_back")
Order = namedtuple("Order", "token kind route")


def route_id(points_e7, stays):
    """Nome da rota, tirado do conteudo. Igual ao Rota::conta() do corte.h."""
    dados = bytes([stays, len(points_e7)]) + b"".join(
        struct.pack("<ii", *p) for p in points_e7)
    return binascii.crc_hqx(dados, 0xFFFF) or 1


def parse_route(line):
    """Route de `ROTA,id,n,fim,lat,lon,...` (graus x 1e7), ou None.

    Uma rota a que falte um ponto nao e uma rota mais curta: e outra, que
    ninguem pediu. Por isso conferem-se a contagem e o nome.
    """
    partes = line.split(",")
    if partes[0] != "ROTA":
        return None
    try:
        nome, n, fim, *resto = (int(x) for x in partes[1:])
        if fim not in (0, 1) or not 1 <= n <= MAX_POINTS or len(resto) != 2 * n:
            return None
        e7 = list(zip(resto[::2], resto[1::2]))
        if any(abs(la) > 900000000 or abs(lo) > 1800000000 for la, lo in e7):
            return None
        if route_id(e7, fim) != nome:
            return None
    except (ValueError, struct.error):
        return None
    return Route(nome, tuple((la / 1e7, lo / 1e7) for la, lo in e7), fim == 0)


def parse_order(line):
    """Order de `ORDEM,senha,tipo,rota`, ou None."""
    partes = line.split(",")
    if partes[0] != "ORDEM" or len(partes) != 4:
        return None
    try:
        senha, tipo, rota = (int(x) for x in partes[1:])
    except ValueError:
        return None
    if tipo not in (START, RETURN, STOP) or senha <= 0:
        return None
    return Order(senha, tipo, rota)


def farthest_m(route, home):
    """Metros da casa ao ponto mais afastado da rota."""
    return max(haversine_m(home[0], home[1], la, lo) for la, lo in route.points)


class Mission:
    """Uma rota com uma casa, e a paragem para onde o barco vai agora.

    `nav` e um WaypointNav normal, portanto o nav_step() do main.py segue-a
    sem saber que veio do telemovel.
    """

    def __init__(self, route, home, arrival_radius_m):
        self.route = route
        self.home = home
        ida = list(route.points)
        self._path = ida + ida[-2::-1] + [home]
        self.nav = WaypointNav(self._path if route.comes_back else ida,
                               arrival_radius_m=arrival_radius_m)

    @property
    def step(self):
        return self.nav.index

    @property
    def done(self):
        return self.nav.done

    @property
    def returning(self):
        return self.nav.index >= len(self.route.points)

    def go_home(self):
        """Voltar ja, pelos pontos por onde passou."""
        n = len(self.route.points)
        if self.nav.index < n:
            self.nav.index = 2 * n - 1 - self.nav.index
        self.nav.waypoints = self._path

    def describe(self):
        n = len(self.route.points)
        i = self.nav.index
        if self.done:
            return "rota acabada"
        if i < n:
            return f"a caminho do ponto {i + 1} de {n}"
        if i == 2 * n - 1:
            return "a voltar, a caminho de casa"
        return f"a voltar, a caminho do ponto {2 * n - 1 - i}"
