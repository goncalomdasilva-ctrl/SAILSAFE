"""O Pi obedece a trava do ESP32.

Sem isto, um ESP32 que reiniciasse a meio de uma missao ficava travado e o
Pi continuava em NAV. Uma falha curta de GPS mandava 0/0, que e o comando
que abre a trava, e a propulsao voltava sem ninguem ter mandado.

O segundo teste corre o main.py inteiro contra o ESP32 falso do motor_bench.
Precisa de pyserial; sem ele e saltado, e di-lo.

Correr com: python3 tests/test_trava_esp32.py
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

from communication.serial_link import is_lock_notice, serial  # noqa: E402
from tools.motor_bench import PWM_STOP, FakeEsp32  # noqa: E402

FIRMWARE = os.path.join(RAIZ, "..", "esp32", "esp32.ino")


def test_reconhece_as_mensagens_do_firmware():
    """As frases vem do esp32.ino: se la mudarem, isto falha."""
    with open(FIRMWARE, encoding="utf-8") as f:
        frases = re.findall(r'Serial\.println\("([^"]*)"\)', f.read())
    travadas = [x for x in frases if is_lock_notice(x)]
    assert any("no arranque" in x for x in travadas)
    assert any("FAILSAFE" in x for x in travadas)
    assert any("ignorado" in x for x in travadas)
    assert not is_lock_notice("Parado. Propulsao DESTRAVADA")
    assert not is_lock_notice("Left: 1200 us | Right: 1200 us")


def test_reinicio_do_esp32_em_nav_desarma():
    if serial is None:
        print("    (saltado: falta o pyserial)")
        return
    mestre, escravo = pty.openpty()
    tty.setraw(mestre)
    tty.setraw(escravo)
    esp = FakeEsp32()

    def ponte():
        while True:
            try:
                esp.write(os.read(mestre, 256))
                if esp.rx:
                    os.write(mestre, esp.read(9999))
            except OSError:
                return

    threading.Thread(target=ponte, daemon=True).start()
    with tempfile.TemporaryDirectory() as d:
        fifo = os.path.join(d, "ctl")
        os.mkfifo(fifo)
        p = subprocess.Popen(
            [sys.executable, "main.py", "--sim-motores", "--no-tty",
             "--esp32-port", os.ttyname(escravo), "--control-fifo", fifo],
            cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True)
        linhas = []
        threading.Thread(target=lambda: linhas.extend(iter(p.stdout.readline, "")),
                         daemon=True).start()

        def espera(cond, limite=8.0):
            fim = time.monotonic() + limite
            while time.monotonic() < fim:
                if cond():
                    return True
                time.sleep(0.02)
            return False

        try:
            assert espera(lambda: any("Caminhos" in x for x in linhas)), linhas
            with open(fifo, "w") as f:
                f.write("n\n")
            assert espera(lambda: esp.left > PWM_STOP), "nunca houve propulsao"

            antes = len(esp.recebidos)
            esp.locked = esp.failsafe = True          # o ESP32 reiniciou
            esp.left = esp.right = PWM_STOP
            esp._diz("PROPULSAO TRAVADA no arranque - enviar 'L: 0 R: 0' "
                     "para destravar")

            assert espera(lambda: any("travou a propulsao -> DISARMED" in x
                                      for x in linhas)), linhas[-5:]
            time.sleep(1.0)
            assert esp.locked, "o Pi abriu a trava sozinho"
            assert esp.left == esp.right == PWM_STOP
            assert not [c for c in esp.recebidos[antes:]
                        if c.split() == ["L:", "0", "R:", "0"]]
        finally:
            p.terminate()
            p.wait(timeout=5)
            os.close(mestre)
            os.close(escravo)


def _run():
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
        print(f"OK  {fn.__name__}")
    print(f"\n{len(tests)} testes passaram.")


if __name__ == "__main__":
    _run()
