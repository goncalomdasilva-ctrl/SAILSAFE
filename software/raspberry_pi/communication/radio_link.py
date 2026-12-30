"""Ligacao serie a placa de radio do barco (software/radio).

Faz tres coisas, e nenhuma delas comanda motores:

1. DIZ a placa em que estado esta o Pi, com `PI,<estado>,...`. A placa so
   aceita ligar os reles com o Pi em DISARMED, portanto se isto se calar o
   barco nao liga. A posicao e o resto seguem para a pagina do telemovel.
2. OUVE da placa se os reles estao fechados, com `BARCO,...`. Sem corrente
   nos ESCs, um Pi em ARMED ou em NAV esta a mandar em nada -- e, se a
   corrente voltasse, os motores arrancavam com quem ja nao esta a olhar.
3. OUVE a rota e as ordens do telemovel, com `ROTA,...` e `ORDEM,...`, e
   entrega-as ao main.py, que e quem decide.

-------------------------------------------------------------------------
"NAO SEI" CONTA COMO ABERTO

`relays` tem tres valores: True, False e None. None quer dizer que a placa
nao fala ha mais de STALE_S, e quem decide trata-o como False. Um ultimo
"fechados" que ficou na memoria nao prova nada sobre agora.

O QUE ISTO NUNCA MANDA

A placa tem uma palavra de bancada, que dispensa o Pi da regra acima. Serve
para ensaiar na mesa e nao sai daqui: um programa que pode desligar a sua
propria guarda nao tem guarda.
-------------------------------------------------------------------------
"""

import time
from collections import namedtuple

from control.mission import parse_order, parse_route

try:
    import serial
    _SERIAL_ERRORS = (serial.SerialException, OSError)
except ImportError:  # pragma: no cover - PC sem pyserial
    serial = None
    _SERIAL_ERRORS = (OSError,)

BAUD = 115200
TELL_S = 0.5          # a placa da o Pi por calado aos 2 s
STALE_S = 2.5         # a placa fala uma vez por segundo, e logo que algo muda
MAX_LINES = 20
MAX_BUF = 4096        # uma rota de 30 pontos sao quase 800 caracteres

STATES = ("DISARMED", "ARMED", "NAV")

# Os numeros sao os do `enum Motivo` em software/radio/corte.h.
MOTIVOS = {
    0: "",
    1: "a placa acabou de ligar",
    2: "interruptor de terra",
    3: "ordem de terra",
    4: "sem radio ha 3 s",
    5: "a placa encravou e reiniciou",
}

BoardStatus = namedtuple("BoardStatus", "linked relays motivo bench signal")


def format_status(state, position=None, heading=None, speed=None, volts=(),
                  route=0, step=0, done=False, sim=False, order=0, reply=0,
                  home=None):
    """A linha que diz a placa como esta o Pi.

    Campo que nao se sabe vai vazio, e nunca a zero: zero e um rumo e uma
    tensao, e a pagina mostrava-os como medidos.
    """
    if state not in STATES:
        raise ValueError(f"estado desconhecido: {state!r}")
    lat, lon = position if position is not None else (None, None)
    v = (tuple(volts) + (None, None, None))[:3]
    campos = [
        "" if lat is None else f"{lat:.7f}",
        "" if lon is None else f"{lon:.7f}",
        "" if heading is None else f"{round(heading) % 360}",
        "" if speed is None else f"{speed:.1f}",
    ] + ["" if x is None else f"{x:.1f}" for x in v]
    campos += [str(route), str(step), str(int(done)), str(int(sim)),
               str(order), str(reply)]
    campos += ["", ""] if home is None else [f"{x:.7f}" for x in home]
    return f"PI,{state}," + ",".join(campos) + "\n"


def parse_status(line):
    """BoardStatus de uma linha `BARCO,...`, ou None se nao for uma inteira."""
    partes = line.split(",")
    if partes[0] != "BARCO":
        return None
    try:
        c = dict(p.split("=", 1) for p in partes[2:])
        motivo = int(c["motivo"])
        return BoardStatus(
            linked=_bit(c["lig"]), relays=_bit(c["reles"]),
            motivo=MOTIVOS.get(motivo, f"motivo {motivo}"),
            bench=_bit(c["banc"]), signal=int(c["sinal"]))
    except (KeyError, ValueError):
        return None


def _bit(texto):
    if texto not in ("0", "1"):
        raise ValueError(texto)
    return texto == "1"


class RadioLink:
    """Placa de radio do barco. Nao bloqueia e nunca lanca excecao."""

    def __init__(self, port, baud=BAUD, clock=time.monotonic):
        self.port = port
        self.baud = baud
        self.ser = None
        self.problem = "a placa de radio ainda nao respondeu"
        self._clock = clock
        self._buf = b""
        self._status = None
        self._status_t = None
        self._told = None
        self._told_t = None
        self.route = None          # ultima rota inteira que a placa entregou
        self._order = None         # ordem por tratar
        self._seen = 0             # senha da ultima ordem recebida
        self._reply = 0            # o que se respondeu a essa

    @property
    def is_open(self):
        return self.ser is not None and self.ser.is_open

    def connect(self):
        """Tenta abrir a porta. Nao espera pela placa: abrir pode reinicia-la,
        e ate ela voltar a falar `relays` e None."""
        if serial is None:
            self.problem = "pyserial nao instalado"
            return False
        try:
            self.ser = serial.Serial(self.port, self.baud, timeout=0,
                                     write_timeout=0.2)
        except _SERIAL_ERRORS as e:
            self.ser = None
            self.problem = f"porta {self.port} indisponivel: {e}"
            return False
        self._buf = b""
        self._status = self._status_t = self._told = self._told_t = None
        self.problem = "a placa de radio ainda nao respondeu"
        return True

    def close(self, why="ligacao fechada"):
        if self.ser is not None:
            try:
                self.ser.close()
            except _SERIAL_ERRORS:
                pass
        self.ser = None
        self._status = self._status_t = None
        self.problem = why

    def due(self, state):
        """Esta na altura de dizer? De TELL_S em TELL_S, e logo que mude."""
        return self.is_open and (
            state != self._told or self._told_t is None
            or self._clock() - self._told_t >= TELL_S)

    def tell(self, state, **dados):
        """Diz a placa o estado do Pi. True se saiu."""
        if not self.is_open:
            return False
        try:
            self.ser.write(format_status(
                state, order=self._seen, reply=self._reply,
                **dados).encode("ascii"))
        except _SERIAL_ERRORS as e:
            self.close(f"falha de escrita: {e}")
            return False
        self._told, self._told_t = state, self._clock()
        return True

    def poll(self):
        """Le o que houver. Devolve as linhas que nao sao o estado normal."""
        if not self.is_open:
            return []
        try:
            n = self.ser.in_waiting
            if n:
                self._buf += self.ser.read(n)
        except _SERIAL_ERRORS as e:
            self.close(f"falha de leitura: {e}")
            return []
        outras = []
        for _ in range(MAX_LINES):
            if b"\n" not in self._buf:
                break
            raw, self._buf = self._buf.split(b"\n", 1)
            linha = raw.decode("ascii", errors="replace").strip()
            estado = parse_status(linha)
            rota = parse_route(linha)
            ordem = parse_order(linha)
            if estado is not None:
                self._status, self._status_t = estado, self._clock()
            elif rota is not None:
                self.route = rota
            elif ordem is not None:
                # A placa repete a ordem ate ter resposta. So a primeira conta.
                if ordem.token != self._seen:
                    self._seen, self._reply = ordem.token, 0
                    self._order = ordem
            elif linha.startswith("TERRA,"):
                # As duas placas sao iguais por fora. Esta nao manda em reles.
                self._status = self._status_t = None
                self.problem = "e a placa de TERRA que esta ligada ao Pi"
            elif linha:
                outras.append(linha)
        if len(self._buf) > MAX_BUF:
            self._buf = b""
        return outras

    def take_order(self):
        """A ordem por tratar, uma unica vez. None se nao houver."""
        ordem, self._order = self._order, None
        return ordem

    def answer(self, reply):
        """Responde a ultima ordem. Sai no proximo tell(), que passa a ser ja."""
        self._reply = reply
        self._told_t = None

    @property
    def status(self):
        """Ultimo BoardStatus, ou None se nao houver um recente."""
        if self._status_t is None or self._clock() - self._status_t > STALE_S:
            return None
        return self._status

    @property
    def relays(self):
        """True fechados, False abertos, None nao se sabe."""
        s = self.status
        return None if s is None else s.relays

    def why_open(self):
        """Porque e que nao se pode contar com os motores, numa frase."""
        s = self.status
        if s is None:
            return ("a placa de radio calou-se" if self._status is not None
                    else self.problem)
        if s.relays:
            return ""
        return "reles abertos" + (f" ({s.motivo})" if s.motivo else "")
