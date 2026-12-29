/* SAILSAFE - teste das duas placas de radio (LilyGO T3 LoRa32 V1.6.1, 868 MHz)

   O MESMO programa vai para as duas. Cada placa manda uma mensagem de 2 em 2
   segundos e mostra no ecra o que ouve da outra: forca do sinal, mensagens
   perdidas e ha quanto tempo a ouviu.

   Nao liga nem corta nada: nenhum pino de rele e usado aqui.
   NUNCA ligar a corrente sem a antena enroscada.

   Arduino IDE
     Placa:       ESP32 -> TTGO LoRa32-OLED (Board Revision: TTGO LoRa32 V2.1 (1.6.1))
     Bibliotecas: RadioLib 8 (Jan Gromes; a 7 nao serve) e U8g2 (oliver)         */

#include <RadioLib.h>
#include <SPI.h>
#include <U8g2lib.h>
#include <Wire.h>

// pinos da placa: nao mudar
constexpr int P_SCK = 5, P_MISO = 19, P_MOSI = 27, P_CS = 18, P_RST = 23, P_DIO0 = 26, P_DIO1 = 33;
constexpr int P_SDA = 21, P_SCL = 22, P_LED = 25;

// 869,525 MHz: na faixa de 869,4 a 869,65, que permite emitir ate 10 % do tempo
constexpr uint32_t FREQ_HZ = 869525000;
constexpr uint32_t INTERVALO_MS = 2000;
constexpr uint32_t PERDIDA_MS = 6000;

SX1276 radio = new Module(P_CS, P_DIO0, P_RST, P_DIO1);
U8G2_SSD1306_128X64_NONAME_F_HW_I2C ecra(U8G2_R0, U8X8_PIN_NONE, P_SCL, P_SDA);

volatile bool chegou = false;
void IRAM_ATTR aoReceber(void) { chegou = true; }

uint16_t eu = 0, outra = 0;
uint32_t enviadas = 0, recebidas = 0, perdidas = 0, ultimaSeq = 0;
uint32_t ouvidaEm = 0, proxima = 0, desenhoEm = 0, apagaLed = 0;
float rssi = 0, snr = 0;
int rssiLa = 0;                       // com que forca a outra placa nos ouve (0 = ainda nao)
int erroEnvio = 0;

void escreve(int y, const char *fmt, ...) {
  char t[40];
  va_list a;
  va_start(a, fmt);
  vsnprintf(t, sizeof t, fmt, a);
  va_end(a);
  ecra.drawStr(0, y, t);
}

void desenha() {
  ecra.clearBuffer();
  ecra.setFont(u8g2_font_7x13B_tf);
  if (!recebidas) {
    escreve(11, "SAILSAFE %04X", eu);
    ecra.setFont(u8g2_font_6x10_tf);
    escreve(30, "A procura da outra");
    escreve(43, "placa...");
  } else {
    const uint32_t ha = millis() - ouvidaEm;
    escreve(11, ha < PERDIDA_MS ? "LIGADA A %04X" : "PERDI %04X", outra);
    ecra.setFont(u8g2_font_6x10_tf);
    escreve(25, "Sinal %d dBm", (int)rssi);
    if (rssiLa) escreve(36, "La    %d dBm", rssiLa);
    escreve(47, "Ha %lu s  SNR %d", (unsigned long)(ha / 1000), (int)snr);
  }
  if (erroEnvio) escreve(62, "ERRO ENVIO %d", erroEnvio);
  else escreve(62, "Tx%lu Rx%lu X%lu", (unsigned long)enviadas, (unsigned long)recebidas, (unsigned long)perdidas);
  ecra.sendBuffer();
}

void envia() {
  char m[40];
  snprintf(m, sizeof m, "SAILT1,%04X,%lu,%d", eu, (unsigned long)++enviadas, recebidas ? (int)rssi : 0);
  erroEnvio = radio.transmit(m);
  chegou = false;                     // o fim do envio tambem da sinal neste pino
  radio.startReceive();
  Serial.printf("enviei  %s  (%d)\n", m, erroEnvio);
}

void recebe() {
  String m;
  const int e = radio.readData(m);
  const float r = radio.getRSSI(), s = radio.getSNR();
  radio.startReceive();
  unsigned id;
  unsigned long seq;
  int la;
  if (e != RADIOLIB_ERR_NONE || sscanf(m.c_str(), "SAILT1,%x,%lu,%d", &id, &seq, &la) != 3 || id == eu) {
    Serial.printf("ignorei uma mensagem (%d)\n", e);
    return;
  }
  // numeros em falta = mensagens perdidas; se recomecou do principio, a outra reiniciou
  if (id == outra && seq > ultimaSeq) perdidas += seq - ultimaSeq - 1;
  outra = id;
  ultimaSeq = seq;
  rssi = r;
  snr = s;
  rssiLa = la;
  recebidas++;
  ouvidaEm = millis();
  digitalWrite(P_LED, HIGH);
  apagaLed = millis() + 80;
  Serial.printf("ouvi    %s  sinal %.0f dBm  SNR %.1f  perdidas %lu\n", m.c_str(), r, s, (unsigned long)perdidas);
}

void setup() {
  Serial.begin(115200);
  pinMode(P_LED, OUTPUT);
  eu = (uint16_t)(ESP.getEfuseMac() >> 32);      // os ultimos 4 algarismos do endereco da placa
  ecra.begin();
  SPI.begin(P_SCK, P_MISO, P_MOSI, P_CS);

  ConfigLoRa_t c;                               // 125 kHz e palavra de rede privada, de origem
  c.frequency = FREQ_HZ;
  c.spreadingFactor = 7;
  c.codingRate = 5;
  c.power = 14;
  const int e = radio.begin(c);
  if (e == RADIOLIB_ERR_NONE) radio.setCRC(true);
  Serial.printf("\nSAILSAFE teste de radio, placa %04X, radio: %d\n", eu, e);
  if (e != RADIOLIB_ERR_NONE) {
    ecra.clearBuffer();
    ecra.setFont(u8g2_font_7x13B_tf);
    escreve(14, "RADIO NAO");
    escreve(30, "RESPONDE %d", e);
    ecra.sendBuffer();
    for (;;) delay(1000);
  }
  radio.setIrqAction(aoReceber);
  radio.startReceive();
  proxima = millis() + 500 + esp_random() % 1500;
}

void loop() {
  if (chegou) {
    chegou = false;
    recebe();
  }
  const uint32_t agora = millis();
  if ((int32_t)(agora - proxima) >= 0) {
    envia();
    // um bocadinho ao acaso, para as duas nao falarem sempre ao mesmo tempo
    proxima = millis() + INTERVALO_MS - 200 + esp_random() % 400;
  }
  if (apagaLed && (int32_t)(agora - apagaLed) >= 0) {
    digitalWrite(P_LED, LOW);
    apagaLed = 0;
  }
  if (agora - desenhoEm >= 250) {
    desenhoEm = agora;
    desenha();
  }
}
