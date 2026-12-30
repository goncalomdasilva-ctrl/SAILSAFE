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
from control import mission as ms  # noqa: E402
from main import MISSION_START, mission_from  # noqa: E402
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
    assert format_status("DISARMED") == "PI,DISARMED,,,,,,,,0,0,0,0,0,0,,\n"


def test_linha_completa():
    assert (format_status("NAV", position=(38.722334, -9.1393366),
                          heading=359.7, speed=1.44, volts=(11.8, None, 12.1))
            == "PI,NAV,38.7223340,-9.1393366,0,1.4,11.8,,12.1,0,0,0,0,0,0,,\n")


def test_estado_desconhecido_nao_sai():
    try:
        format_status("BANCADA")
    except ValueError:
        return
    raise AssertionError("aceitou um estado que nao existe")


def test_cabe_na_linha_da_placa():
    maximo = int(re.search(r"static char l\[(\d+)\]", le_firmware("radio.ino")).group(1))
    pior = format_status("DISARMED", position=(-89.1234567, -179.1234567),
                         heading=359, speed=25.4, volts=(25.5, 25.5, 25.5),
                         route=65535, step=60, done=True, sim=True,
                         order=2**32 - 1, reply=15,
                         home=(-89.1234567, -179.1234567))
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
    # Os campos da linha do Pi, um a um, pela ordem em que a placa os le.
    assert f"char *campo[{len(format_status('NAV').split(','))}]" in ino
    assert re.search(r'printf\("ROTA,%u,%d,%d"', ino)
    assert re.search(r'printf\("ORDEM,%lu,%d,%u\\n"', ino)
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

    def manda(self, texto):
        os.write(self.fd, (texto + "\r\n").encode())

    def ordem(self, senha, tipo, rota=0):
        for _ in range(3):                    # a placa repete ate ter resposta
            self.manda(f"ORDEM,{senha},{tipo},{rota}")

    def campo(self, i):
        return self.pi[-1].split(",")[i] if self.pi else None

    def resposta(self, senha):
        c = self.pi[-1].split(",") if self.pi else []
        return int(c[14]) if len(c) > 14 and c[13] == str(senha) else None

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
        # Posicao e rumo sao inventados em simulacao: seguem marcados como tal.
        assert all(x.split(",")[12] == "1" for x in b.placa.pi), b.placa.pi[-1]


@com_pyserial
def test_sem_pedir_simulacao_nada_inventado_segue():
    with Bancada() as b:
        time.sleep(0.8)
        assert all(x.split(",")[2:5] == ["", "", ""] and x.split(",")[12] == "0"
                   for x in b.placa.pi), b.placa.pi[-1]


def linha_rota(metros, fim=0):
    e7 = [(round(la * 1e7), round(lo * 1e7))
          for la, lo in mission_from(*MISSION_START, metros)]
    nome = ms.route_id(e7, fim)
    return nome, f"ROTA,{nome},{len(e7)},{fim}," + ",".join(f"{a},{c}" for a, c in e7)


@com_pyserial
def test_rota_do_telemovel_ate_ao_fim():
    with Bancada("--sim") as b:
        p = b.placa
        nome, texto = linha_rota([(5, 0), (10, 0)])
        p.ordem(16, ms.START, nome)
        b.espera(lambda: p.resposta(16) == ms.R_SEM_ROTA)
        p.manda(texto[:-3])                       # chegou cortada
        p.manda(texto)
        b.espera(lambda: p.campo(9) == str(nome))
        assert p.estado_do_pi() == "DISARMED", "a rota sozinha pos o barco a andar"
        p.ordem(17, ms.START, nome)
        b.espera(lambda: p.resposta(17) == ms.R_ACEITE and p.estado_do_pi() == "NAV")
        assert p.campo(15) and p.campo(16), "nao disse onde e a casa"
        outra, texto2 = linha_rota([(9, 9)])
        p.manda(texto2)                           # a meio do caminho nao troca
        p.ordem(18, ms.START, nome)
        b.espera(lambda: p.resposta(18) == ms.R_A_NAVEGAR)
        assert p.campo(9) == str(nome)
        b.espera(lambda: p.campo(11) == "1", 40.0)
        assert p.campo(10) == "4"
        b.espera(lambda: p.estado_do_pi() == "DISARMED")
        assert sum("ROTA" in x for x in b.linhas) >= 1
        b.espera(lambda: p.campo(9) == str(outra))    # agora, parado, ja aceita
        assert p.campo(10) == "0" and p.estado_do_pi() == "DISARMED"
        assert b.esp.left == b.esp.right == PWM_STOP


@com_pyserial
def test_corte_a_meio_da_rota_continua_so_com_ordem():
    with Bancada("--sim-motores") as b:
        p = b.placa
        nome, texto = linha_rota([(5, 0), (40, 0)])
        p.manda(texto)
        b.espera(lambda: p.campo(9) == str(nome))
        p.ordem(16, ms.START, nome)
        b.espera(lambda: p.resposta(16) == ms.R_RELES)
        assert p.estado_do_pi() == "DISARMED"
        p.liga()
        b.espera(lambda: b.disse("motores com corrente"))
        time.sleep(1.0)
        assert p.estado_do_pi() == "DISARMED", "a ordem recusada ficou guardada"
        p.ordem(17, ms.START, nome)
        b.espera(lambda: p.campo(10) == "1", 15.0)     # passou o ponto 1
        b.espera(lambda: b.esp.left > PWM_STOP)
        p.corta()
        b.espera(lambda: p.estado_do_pi() == "DISARMED", 1.5)
        assert b.esp.left == b.esp.right == PWM_STOP
        p.liga()
        time.sleep(1.5)
        assert p.estado_do_pi() == "DISARMED", "voltou a andar sozinho"
        p.ordem(18, ms.START, nome)
        b.espera(lambda: p.estado_do_pi() == "NAV")
        assert p.campo(10) == "1", "recomecou do ponto 1 em vez de continuar"
        p.ordem(19, ms.RETURN)
        b.espera(lambda: p.resposta(19) == ms.R_ACEITE and p.campo(10) == "2")
        assert p.estado_do_pi() == "NAV"
        p.ordem(20, ms.STOP)
        b.espera(lambda: p.estado_do_pi() == "DISARMED" and p.resposta(20) == ms.R_ACEITE, 1.5)
        assert b.esp.left == b.esp.right == PWM_STOP


@com_pyserial
def test_rota_longe_de_mais():
    with Bancada("--sim", "--alcance", "50") as b:
        nome, texto = linha_rota([(20, 0), (60, 0)])
        b.placa.manda(texto)
        b.placa.ordem(16, ms.START, nome)
        b.espera(lambda: b.placa.resposta(16) == ms.R_LONGE)
        assert b.placa.estado_do_pi() == "DISARMED"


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
