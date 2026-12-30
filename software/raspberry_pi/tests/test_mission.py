"""Rota do telemovel: leitura, caminho de volta, recusas e contrato com a placa.

Correr com: python3 tests/test_mission.py
"""

import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import main  # noqa: E402
from control import mission as ms  # noqa: E402
from control.heading import HeadingController  # noqa: E402
from control.mission import (  # noqa: E402
    Mission, Order, Route, farthest_m, parse_order, parse_route, route_id)
from control.navigation import haversine_m  # noqa: E402
from control.sources import SimulatedBoat  # noqa: E402

CASA = (38.7360, -9.1400)
EXEMPLO = [(387360000, -91400000), (387369000, -91388000)]


def le_firmware(nome):
    with open(os.path.join(RAIZ, "..", "radio", nome), encoding="utf-8") as f:
        return f.read()


def linha(e7, fim=0):
    return (f"ROTA,{route_id(e7, fim)},{len(e7)},{fim},"
            + ",".join(f"{a},{b}" for a, b in e7))


def rota(*metros, volta=True):
    return Route(7, tuple(main.mission_from(*CASA, metros)), volta)


# --- ler o que a placa entrega -------------------------------------------

def test_mesmo_nome_que_a_placa():
    m = re.search(r"r\.id == (\d+), \"nome da rota", le_firmware("tests/test_corte.cpp"))
    assert route_id(EXEMPLO, 0) == int(m.group(1))
    assert route_id(EXEMPLO, 1) != route_id(EXEMPLO, 0)
    assert route_id(EXEMPLO[::-1], 0) != route_id(EXEMPLO, 0)


def test_le_rota():
    r = parse_route(linha(EXEMPLO))
    assert r.comes_back and r.points == ((38.736, -9.14), (38.7369, -9.1388))
    assert not parse_route(linha(EXEMPLO, 1)).comes_back


def test_rota_estragada_nao_e_rota():
    boa = linha(EXEMPLO)
    for i in range(len(boa)):
        assert parse_route(boa[:i]) is None, boa[:i]
        for c in "09,-x":
            if boa[i] != c:
                assert parse_route(boa[:i] + c + boa[i + 1:]) is None
    assert parse_route(linha([])) is None
    assert parse_route(linha(EXEMPLO * 16)) is None          # 32 pontos
    assert parse_route(linha([(900000001, 0)])) is None


def test_le_ordem():
    assert parse_order("ORDEM,81,1,55742") == Order(81, ms.START, 55742)
    for ma in ("ORDEM,81,1", "ORDEM,81,4,5", "ORDEM,0,1,5", "ORDEM,a,1,5",
               "ORDEM,81,1,5,6", "ROTA,81,1,5"):
        assert parse_order(ma) is None, ma


def test_numeros_iguais_aos_da_placa():
    corte = le_firmware("corte.h")

    def enum(nome):
        corpo = re.search(r"enum %s \{(.*?)\};" % nome, corte, re.S).group(1)
        return {k: int(v) for k, v in re.findall(r"(\w+) = (\d+)", corpo)}
    ordens = enum("Ordem")
    assert (ms.START, ms.RETURN, ms.STOP) == (
        ordens["O_COMECAR"], ordens["O_VOLTAR"], ordens["O_PARAR"])
    da_placa = {k: v for k, v in enum("Resposta").items()
                if k not in ("R_ESPERA", "R_SEM_PI")}
    do_pi = {k: v for k, v in vars(ms).items() if k.startswith("R_")}
    assert da_placa == do_pi
    assert set(ms.TEXTO) == set(do_pi.values())
    assert int(re.search(r"MAX_PONTOS = (\d+)", corte).group(1)) == ms.MAX_POINTS
    assert 2 * ms.MAX_POINTS <= 63, "o passo vai em 6 bits"


# --- o caminho -----------------------------------------------------------

def visita(m, inicio=CASA, volta_em=None, passos=20000):
    """Corre a missao no barco sintetico. Devolve as paragens feitas."""
    barco = SimulatedBoat(*inicio, heading=0.0, yaw_gain=0.4, speed_ms=6.0)
    ctrl = HeadingController(kp=2.0, max_steer=100.0)
    feitas, antes = [], m.step
    for _ in range(passos):
        if volta_em is not None and m.step == volta_em:
            m.go_home()
            volta_em, antes = None, m.step
        p = main.nav_step(m.nav, ctrl, barco)
        for i in range(antes, m.step):
            feitas.append(m.nav.waypoints[i])
        antes = m.step
        if p.done:
            return feitas, barco.position()
    raise AssertionError(f"nao acabou: {m.describe()}")


def test_vai_por_ordem_e_volta_pelos_mesmos():
    r = rota((30, 0), (30, 30), (60, 30))
    feitas, fim = visita(Mission(r, CASA, 4.0))
    a, b, c = r.points
    assert feitas == [a, b, c, b, a, CASA]
    assert haversine_m(*fim, *CASA) <= 4.0


def test_um_ponto_so():
    r = rota((30, 0))
    assert visita(Mission(r, CASA, 4.0))[0] == [r.points[0], CASA]


def test_fica_no_ultimo():
    r = rota((30, 0), (30, 30), volta=False)
    m = Mission(r, CASA, 4.0)
    feitas, fim = visita(m)
    assert feitas == list(r.points) and m.step == 2 and m.done
    assert haversine_m(*fim, *r.points[-1]) <= 4.0
    m.go_home()                                  # e ainda pode voltar
    assert not m.done
    assert visita(m, fim)[0] == [r.points[0], CASA]


def test_voltar_ja_so_passa_por_onde_ja_passou():
    r = rota((30, 0), (30, 30), (60, 30), (60, 60))
    p = list(r.points)
    for k in range(4):
        for volta in (True, False):
            m = Mission(r._replace(comes_back=volta), CASA, 4.0)
            feitas, _ = visita(m, volta_em=k)
            assert feitas == p[:k] + p[:k][::-1] + [CASA], (k, volta, feitas)


def test_voltar_duas_vezes_nao_muda_nada():
    m = Mission(rota((30, 0), (30, 30), (60, 30)), CASA, 4.0)
    m.nav.index = 2
    m.go_home()
    antes = m.step
    m.go_home()
    assert m.step == antes and m.returning


def test_diz_para_onde_vai():
    m = Mission(rota((30, 0), (30, 30), (60, 30)), CASA, 4.0)
    ditos = []
    for i in range(7):
        m.nav.index = i
        ditos.append(m.describe())
    assert ditos == [
        "a caminho do ponto 1 de 3", "a caminho do ponto 2 de 3",
        "a caminho do ponto 3 de 3", "a voltar, a caminho do ponto 2",
        "a voltar, a caminho do ponto 1", "a voltar, a caminho de casa",
        "rota acabada"]


# --- quando recusa -------------------------------------------------------

def test_recusas():
    r = rota((30, 0), (30, 30))
    bom = dict(ordem=Order(1, ms.START, r.id), state=main.DISARMED, route=r,
               mission=None, nav_mode=main.NAV_COM_MOTORES, relays=True,
               serie=True, fix=True, casa=CASA, alcance_m=300.0)
    m = Mission(r, CASA, 4.0)
    volta = Order(1, ms.RETURN, 0)

    def recusa(**muda):
        return main.recusa_ordem(**{**bom, **muda})
    assert recusa() == 0
    assert recusa(state=main.ARMED) == 0
    assert recusa(state=main.NAV) == ms.R_A_NAVEGAR
    assert recusa(route=None) == ms.R_SEM_ROTA
    assert recusa(ordem=Order(1, ms.START, 8)) == ms.R_SEM_ROTA
    assert recusa(nav_mode=main.NAV_RECUSADO) == ms.R_SEM_RUMO
    assert recusa(relays=False) == recusa(relays=None) == ms.R_RELES
    assert recusa(serie=False) == ms.R_SEM_ESP32
    assert recusa(fix=False) == ms.R_SEM_GPS
    assert recusa(casa=None) == ms.R_SEM_CASA
    assert recusa(alcance_m=40.0) == ms.R_LONGE
    assert recusa(nav_mode=main.NAV_SEM_MOTORES, relays=None, serie=False) == 0
    assert recusa(ordem=volta) == ms.R_SEM_ROTA
    assert recusa(ordem=volta, mission=m) == 0
    assert recusa(ordem=volta, mission=m, alcance_m=1.0) == 0, "voltar nunca e longe"
    assert recusa(ordem=volta, mission=m, relays=False) == ms.R_RELES


def test_distancia():
    assert abs(farthest_m(rota((30, 0), (0, 80)), CASA) - 80) < 0.5


def test_sim_em():
    assert main.parse_args(["--sim-em=38.75,-9.2"]).sim_em == (38.75, -9.2)
    for ma in ("38", "91,0", "a,b", "1,2,3"):
        try:
            sys.stderr = open(os.devnull, "w")
            main.parse_args([f"--sim-em={ma}"])
        except SystemExit:
            continue
        finally:
            sys.stderr = sys.__stderr__
        raise AssertionError(ma)


def _run():
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
        print(f"OK  {fn.__name__}")
    print(f"\n{len(tests)} testes passaram.")


if __name__ == "__main__":
    _run()
