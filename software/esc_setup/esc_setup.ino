// SAILSAFE - ferramenta de configuracao do ESC (ZTW Shark 40A SBEC G2).
//
// ESTE NAO E O FIRMWARE DO BARCO. Nao tem tecto de 30%, nao tem failsafe e
// nao tem trava. Existe so para duas coisas que o firmware normal recusa,
// e bem, porque precisam do sinal no TOPO (2000 us):
//
//   1. Programar "Running Mode" = Forward Only. O ESC vem de fabrica em
//      "Forward and Backward": nesse modo o parado e o MEIO do curso e os
//      1000 us que o esp32.ino manda para parar seriam marcha-atras.
//   2. Calibrar o curso do acelerador (o manual exige-o na 1.a utilizacao).
//
// Depois de usar: gravar outra vez software/esp32. Nunca ir para a agua
// com isto na placa.
//
// Uso (Serial Monitor, 115200, terminacao New Line):
//   TOPO   -> 2000 us. Tem de ser escrito por extenso e em maiusculas, de
//             proposito: com o ESC armado e o motor ligado, TOPO e 100%.
//             Volta sozinho a BAIXO ao fim de 40 s.
//   b      -> 1000 us (baixo). Tambem "baixo" ou "B".
//   Qualquer outra coisa -> BAIXO.
//
// Dica: escrever o proximo comando na caixa do Serial Monitor antes de
// tempo e carregar em Enter so quando se ouve o bipe certo -- os prazos do
// ESC sao de 2 a 3 s.
//
// Arranca em BAIXO. Sinal igual nos dois pinos (GPIO18 e GPIO19), para
// servir a qualquer um dos ESCs; configurar um de cada vez.

#include <ESP32Servo.h>
#include <string.h>

Servo escLeft;
Servo escRight;

const int LEFT_ESC_PIN = 18;
const int RIGHT_ESC_PIN = 19;

const int US_BAIXO = 1000;
const int US_TOPO = 2000;
const unsigned long TOPO_MAX_MS = 40000;

static int atual = US_BAIXO;
static unsigned long topoDesde = 0;
static char buf[32];
static int n = 0;

void aplicar(int us) {
  atual = us;
  escLeft.writeMicroseconds(us);
  escRight.writeMicroseconds(us);
  if (us == US_TOPO) {
    topoDesde = millis();
    Serial.println(">>> TOPO 2000 us  (volta a BAIXO sozinho ao fim de 40 s)");
  } else {
    Serial.println(">>> BAIXO 1000 us");
  }
}

void processar(char *cmd) {
  if (strcmp(cmd, "TOPO") == 0) {
    aplicar(US_TOPO);
    return;
  }
  if (strcmp(cmd, "b") != 0 && strcmp(cmd, "B") != 0 &&
      strcmp(cmd, "baixo") != 0 && strcmp(cmd, "BAIXO") != 0) {
    Serial.println("Comando desconhecido -> BAIXO");
  }
  aplicar(US_BAIXO);
}

void setup() {
  Serial.begin(115200);

  escLeft.setPeriodHertz(50);
  escRight.setPeriodHertz(50);
  escLeft.attach(LEFT_ESC_PIN, US_BAIXO, US_TOPO);
  escRight.attach(RIGHT_ESC_PIN, US_BAIXO, US_TOPO);
  aplicar(US_BAIXO);

  delay(1000);
  Serial.println("SAILSAFE esc_setup - NAO E O FIRMWARE DO BARCO");
  Serial.println("Comandos: TOPO (2000 us) | b (1000 us)");
  aplicar(US_BAIXO);
}

void loop() {
  while (Serial.available()) {
    int c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (n > 0) {
        buf[n] = '\0';
        processar(buf);
        n = 0;
      }
    } else if (n < (int)sizeof(buf) - 1) {
      buf[n++] = (char)c;
    }
  }

  if (atual == US_TOPO && millis() - topoDesde > TOPO_MAX_MS) {
    Serial.println("40 s em TOPO - a voltar a BAIXO");
    aplicar(US_BAIXO);
  }

  delay(10);
}
