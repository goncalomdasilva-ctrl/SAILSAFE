# main.py verdadeiro com o ESP32 dos motores falso. Chamado por cadeia.js.
import os, pty, sys, threading, tty, subprocess, signal
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../raspberry_pi')); sys.path.insert(0,R); os.chdir(R)
from tools.motor_bench import FakeEsp32
m,e=pty.openpty(); tty.setraw(m); tty.setraw(e); esp=FakeEsp32()
def ponte():
    while True:
        try:
            esp.write(os.read(m,256))
            if esp.rx: os.write(m,esp.read(9999))
        except OSError: return
threading.Thread(target=ponte,daemon=True).start()
p=subprocess.Popen([sys.executable,'-u','main.py','--no-tty','--esp32-port',os.ttyname(e),'--radio',sys.argv[1],'--control-fifo','',*sys.argv[2:]])
signal.signal(signal.SIGTERM,lambda *_:p.terminate())
sys.exit(p.wait())
