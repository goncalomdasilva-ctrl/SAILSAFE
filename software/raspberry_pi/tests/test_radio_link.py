"""O Pi e a placa de radio do barco.

Os primeiros testes sao do modulo, com uma porta falsa. Os ultimos correm o
main.py inteiro contra uma placa de radio falsa e o ESP32 falso do
motor_bench. Precisam de pyserial; sem ele sao saltados, e dizem-no.

Correr com: python3 tests/test_radio_link.py
"""

import os
import pty
import re
import subprocess
import sys
import tempfile
import threading
import time
import tty

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from communication import radio_link as rl  # noqa: E402
from communication.radio_link import (  # noqa: E402
    RadioLink, format_status, parse_status)
from tools.motor_bench import PWM_STOP, FakeEsp32  # noqa: E402

FIRMWARE = os.path.join(RAIZ, "..", "radio")


def linha_barco(reles, motivo=0, banc=0, lig=1):
    return (f"BARCO,1234,lig={lig},reles={reles},motivo={motivo},pedido=0,"
            f"pi=1,sinal=-45,seq=7,banc={banc},erro=0")


def le_firmware(nome):
    with open(os.path.join(FIRMWARE, nome), encoding="utf-8") as f:
        return f.read()


class PortaFalsa:
    def __init__(self):
        self.is_open = True
        self.entrada = b""
        self.escrito = []
        self.avaria = False

    @property
    def in_waiting(self):
        if self.avaria:
            raise OSError("desligada")
        return len(self.entrada)

    def read(self, n):
        x, self.entrada = self.entrada[:n], self.entrada[n:]
        return x

    def write(self, dados):
        if self.avaria:
            raise OSError("desligada")
        self.escrito.append(dados.decode())

    def close(self):
        self.is_open = False


def ligada():
    agora = [100.0]
    r = RadioLink("falsa", clock=lambda: agora[0])
    r.ser = PortaFalsa()
    return r, r.ser, agora


# --- a linha que sai -----------------------------------------------------

def test_o_que_nao_se_sabe_vai_vazio():
    assert format_status("DISARMED") == "PI,DISARMED,,,,,,,\n"


def test_linha_completa():
    assert (format_status("NAV", position=(38.722334, -9.1393366),
                          heading=359.7, speed=1.44, volts=(11.8, None, 12.1))
            == "PI,NAV,38.7223340,-9.1393366,0,1.4,11.8,,12.1\n")


def test_estado_desconhecido_nao_sai():
    try:
        format_status("BANCADA")
    except ValueError:
        return
    raise AssertionError("aceitou um estado que nao existe")


def test_cabe_na_linha_da_placa():
    maximo = int(re.search(r"static char l\[(\d+)\]", le_firmware("radio.ino")).group(1))
    pior = format_status("DISARMED", position=(-89.1234567, -179.1234567),
                         heading=359, speed=25.4, volts=(25.5, 25.5, 25.5))
    assert len(pior) < maximo


# --- a linha que entra ---------------------------------------------------

def test_le_o_estado():
    s = parse_status(linha_barco(1))
    assert s.relays and s.linked and not s.bench and s.signal == -45
    s = parse_status(linha_barco(0, motivo=4, banc=1))
    assert not s.relays and s.bench and "radio" in s.motivo


def test_linha_partida_nao_e_estado():
    inteira = linha_barco(1)
    for n in range(len(inteira) - len(",erro=0") - 1):
        s = parse_status(inteira[:n])
        assert s is None, inteira[:n]
    assert parse_status(inteira.replace("reles=1", "reles=x")) is None
    assert parse_status("Left: 1200 us | Right: 1200 us") is None


def test_contrato_com_o_firmware():
    """As frases vem do radio.ino e do corte.h: se la mudarem, isto falha."""
    ino, corte = le_firmware("radio.ino"), le_firmware("corte.h")
    formato = re.search(r'"(BARCO,[^"]*)\\n"', ino).group(1)
    exemplo = re.sub(r"%l?[du]", "1", formato)
    assert parse_status(exemplo) is not None, exemplo
    for estado in rl.STATES:
        assert f'!strcmp(campo[1], "{estado}")' in ino
    enum = re.search(r"enum Motivo \{(.*?)\};", corte, re.S).group(1)
    numeros = {int(n) for n in re.findall(r"M_\w+ = (\d+)", enum)}
    assert numeros == set(rl.MOTIVOS)


# --- a ligacao -----------------------------------------------------------

def test_placa_calada_e_nao_sei():
    r, porta, agora = ligada()
    assert r.relays is None
    porta.entrada = (linha_barco(1) + "\n").encode()
    r.poll()
    assert r.relays is True
    agora[0] += rl.STALE_S + 0.1
    assert r.relays is None
    assert "calou-se" in r.why_open()


def test_linhas_aos_bocados():
    r, porta, _ = ligada()
    for c in (linha_barco(1) + "\r\n").encode():
        assert r.relays is None
        porta.entrada = bytes([c])
        r.poll()
    assert r.relays is True


def test_vale_a_ultima_linha():
    r, porta, _ = ligada()
    porta.entrada = (linha_barco(1) + "\n" + linha_barco(0, 3) + "\n").encode()
    assert r.poll() == []
    assert r.relays is False
    assert r.why_open() == "reles abertos (ordem de terra)"


def test_placa_de_terra_por_engano():
    r, porta, _ = ligada()
    porta.entrada = b"TERRA,1,lig=1,seguir=1,reles=1,motivo=0,ack=1\n"
    r.poll()
    assert r.relays is None
    assert "TERRA" in r.why_open()


def test_cabo_arrancado():
    r, porta, _ = ligada()
    porta.entrada = (linha_barco(1) + "\n").encode()
    r.poll()
    porta.avaria = True
    r.poll()
    assert not r.is_open and r.relays is None and r.why_open()


def test_diz_a_ritmo_certo_e_logo_que_muda():
    r, porta, agora = ligada()
    for _ in range(100):                       # 2 s em voltas de 20 ms
        if r.due("DISARMED"):
            r.tell("DISARMED")
        agora[0] += 0.02
    assert 4 <= len(porta.escrito) <= 5
    assert r.due("ARMED"), "mudou de estado e ficou a espera"
    calado = int(re.search(r"PI_CALADO_MS = (\d+)", le_firmware("corte.h")).group(1))
    assert rl.TELL_S * 1000 * 3 <= calado


def test_nunca_manda_a_palavra_de_bancada():
    for pasta in ("communication", "."):
        for nome in os.listdir(os.path.join(RAIZ, pasta)):
            if nome.endswith(".py"):
                with open(os.path.join(RAIZ, pasta, nome), encoding="utf-8") as f:
                    t = f.read()
                assert not re.search(r"write\([^)]*BANCADA", t), nome
                assert "ENCRAVA" not in t, nome


# --- o main.py inteiro ---------------------------------------------------

class PlacaFalsa:
    """A placa do barco vista pela serie: a regra dos reles e mais nada."""

    def __init__(self, fd):
        self.fd = fd
        self.reles = False
        self.motivo = 1
        self.viva = True
        self.pi = []
        self.acabou = False
        self.fios = [threading.Thread(target=f, daemon=True)
                     for f in (self._le, self._fala)]
        for f in self.fios:
            f.start()

    def _le(self):
        buf = b""
        while True:
            try:
                buf += os.read(self.fd, 256)
            except OSError:
                return
            while b"\n" in buf:
                linha, buf = buf.split(b"\n", 1)
                self.pi.append(linha.decode())

    def _fala(self):
        while not self.acabou:
            if self.viva:
                try:
                    os.write(self.fd, (linha_barco(int(self.reles), self.motivo)
                                       + "\r\n").encode())
                except OSError:
                    return
            time.sleep(0.2)

    def estado_do_pi(self):
        return self.pi[-1].split(",")[1] if self.pi else None

    def liga(self):
        assert self.estado_do_pi() == "DISARMED", "o Pi nao disse DISARMED"
        self.reles, self.motivo = True, 0

    def corta(self, motivo=3):
        self.reles, self.motivo = False, motivo


class Bancada:
    """main.py com as duas placas falsas, comandado pelo FIFO."""

    def __init__(self, *args):
        self.mestres, self.escravos = [], []
        self.esp = FakeEsp32()
        m1, e1 = self._porta()
        self.ponte = threading.Thread(target=self._ponte, args=(m1,), daemon=True)
        self.ponte.start()
        m2, e2 = self._porta()
        self.placa = PlacaFalsa(m2)
        self.dir = tempfile.TemporaryDirectory()
        self.fifo = os.path.join(self.dir.name, "ctl")
        os.mkfifo(self.fifo)
        self.linhas = []
        self.p = subprocess.Popen(
            [sys.executable, "main.py", "--no-tty", "--esp32-port", e1,
             "--radio", e2, "--control-fifo", self.fifo, *args],
            cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        threading.Thread(
            target=lambda: self.linhas.extend(iter(self.p.stdout.readline, "")),
            daemon=True).start()

    def _porta(self):
        m, e = pty.openpty()
        tty.setraw(m)
        tty.setraw(e)
        self.mestres.append(m)
        self.escravos.append(e)
        return m, os.ttyname(e)

    def _ponte(self, m):
        while True:
            try:
                self.esp.write(os.read(m, 256))
                if self.esp.rx:
                    os.write(m, self.esp.read(9999))
            except OSError:
                return

    def tecla(self, k):
        with open(self.fifo, "w") as f:
            f.write(k + "\n")

    def espera(self, cond, limite=8.0):
        fim = time.monotonic() + limite
        while time.monotonic() < fim:
            if cond():
                return True
            time.sleep(0.02)
        raise AssertionError("".join(self.linhas[-12:]))

    def disse(self, texto):
        return any(texto in x for x in self.linhas)

    def __enter__(self):
        self.espera(lambda: self.disse("Caminhos"))
        self.espera(lambda: self.placa.estado_do_pi() == "DISARMED")
        self.espera(lambda: self.disse("reles abertos"))
        return self

    def __exit__(self, *_):
        self.p.terminate()
        self.p.wait(timeout=5)
        # Primeiro os escravos: isso acorda quem esta a ler. So depois de os
        # fios acabarem se fecham os mestres; se nao, um fio antigo escrevia
        # na porta do ensaio seguinte, que herda o mesmo numero.
        self.placa.acabou = True
        for fd in self.escravos:
            os.close(fd)
        for f in self.placa.fios + [self.ponte]:
            f.join(timeout=3)
            assert not f.is_alive()
        for fd in self.mestres:
            os.close(fd)
        self.dir.cleanup()


def com_pyserial(fn):
    def corre():
        if rl.serial is None:
            print("    (saltado: falta o pyserial)")
            return
        fn()
    corre.__name__ = fn.__name__
    return corre


@com_pyserial
def test_so_arma_com_os_reles_fechados():
    with Bancada() as b:
        b.tecla("a")
        b.espera(lambda: b.disse("ARM recusado: reles abertos"))
        assert b.placa.estado_do_pi() == "DISARMED"
        assert b.esp.locked, "abriu a trava num ARM recusado"
        b.placa.liga()
        b.espera(lambda: b.disse("motores com corrente"))
        b.tecla("a")
        b.espera(lambda: b.placa.estado_do_pi() == "ARMED")


@com_pyserial
def test_corte_em_navegacao_desarma_e_nao_volta():
    with Bancada("--sim-motores") as b:
        b.tecla("n")
        b.espera(lambda: b.disse("NAV recusado: reles abertos"))
        b.placa.liga()
        b.espera(lambda: b.disse("motores com corrente"))
        b.tecla("n")
        b.espera(lambda: b.placa.estado_do_pi() == "NAV")
        b.espera(lambda: b.esp.left > PWM_STOP)
        b.placa.corta(motivo=4)
        b.espera(lambda: b.placa.estado_do_pi() == "DISARMED", 1.5)
        assert b.esp.left == b.esp.right == PWM_STOP
        b.placa.liga()                            # de terra voltam a ligar
        time.sleep(1.5)
        assert b.placa.estado_do_pi() == "DISARMED", "voltou a andar sozinho"
        assert b.esp.left == b.esp.right == PWM_STOP


@com_pyserial
def test_placa_calada_desarma():
    with Bancada("--sim-motores") as b:
        b.placa.liga()
        b.espera(lambda: b.disse("motores com corrente"))
        b.tecla("n")
        b.espera(lambda: b.esp.left > PWM_STOP)
        t0 = time.monotonic()
        b.placa.viva = False
        b.espera(lambda: b.disse("calou-se -> DISARMED"), 4.0)
        assert time.monotonic() - t0 < 3.2
        b.espera(lambda: b.esp.left == b.esp.right == PWM_STOP, 0.5)


@com_pyserial
def test_simulacao_sem_motores_nao_precisa_de_reles():
    with Bancada("--sim") as b:
        b.tecla("n")
        b.espera(lambda: b.placa.estado_do_pi() == "NAV")
        time.sleep(0.6)
        assert b.placa.estado_do_pi() == "NAV"
        assert b.esp.left == b.esp.right == PWM_STOP
        # Posicao e rumo sao inventados em simulacao: nao seguem para terra.
        assert all(x.split(",")[2:5] == ["", "", ""] for x in b.placa.pi), b.placa.pi[-1]


@com_pyserial
def test_a_mesma_porta_para_as_duas_placas_e_recusada():
    r = subprocess.run(
        [sys.executable, "main.py", "--no-tty", "--control-fifo", "",
         "--esp32-port", "/dev/nada", "--radio", "/dev/nada"],
        cwd=RAIZ, capture_output=True, text=True, timeout=10)
    assert r.returncode == 2 and "mesma porta" in r.stdout


def _run():
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
        print(f"OK  {fn.__name__}")
    print(f"\n{len(tests)} testes passaram.")


if __name__ == "__main__":
    _run()
