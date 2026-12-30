/* SAILSAFE - placas de radio e corte a distancia (LilyGO T3 LoRa32 V1.6.1, 868 MHz)

   O MESMO programa vai para as duas placas. Quem e quem fica gravado na placa
   ao emparelhar, com tools/emparelhar.ps1:

     BARCO  liga ao Raspberry Pi por USB e manda nos dois reles
     TERRA  cria a rede Wi-Fi e a pagina, e le o interruptor fisico de corte

   A decisao esta em corte.h, testada num PC. Aqui esta so o hardware.
   NUNCA ligar a corrente sem a antena enroscada.

   Compilar: esp32:esp32:ttgo-lora32:Revision=TTGO_LoRa32_v21new
   Bibliotecas: RadioLib 8 (a 7 nao serve) e U8g2

   Tarefas: a do radio trata do radio, dos reles, do interruptor e do watchdog,
   com prioridade. O loop() trata do ecra, da serie e da pagina. Um ecra preso
   ou um telemovel lento nao atrasam um corte.                                 */

#include <LittleFS.h>
#include <Preferences.h>
#include <RadioLib.h>
#include <SPI.h>
#include <U8g2lib.h>
#include <WebServer.h>
#include <WiFi.h>
#include <Wire.h>
#include <esp_task_wdt.h>

#include "corte.h"
#include "pagina.h"

using namespace corte;

// ligacoes internas da placa: nao mudar
constexpr int P_SCK = 5, P_MISO = 19, P_MOSI = 27, P_CS = 18, P_RST = 23, P_DIO0 = 26, P_DIO1 = 33;
constexpr int P_SDA = 21, P_SCL = 22, P_LED = 25;

// Saidas de corte. Escritas por GPIO e nunca por LEDC (OPEN-019): num reset o
// pino fica solto e o rele abre.
constexpr int P_CORTE_BB = 4, P_CORTE_EB = 12;
// Interruptor de terra, entre este pino e o GND. Aberto ou fio partido = corte.
constexpr int P_INTERRUPTOR = 4;

constexpr uint32_t FREQ_HZ = 869525000;   // 869,4 a 869,65 MHz: ate 10 % de emissao
constexpr uint32_t WDT_MS = 1500;
constexpr uint32_t RADIO_MUDO_MS = 10000; // sem ouvir nada, reiniciar o radio

enum Papel { SEM_PAPEL = 0, BARCO = 1, TERRA = 2 };

SX1276 radio = new Module(P_CS, P_DIO0, P_RST, P_DIO1);
U8G2_SSD1306_128X64_NONAME_F_HW_I2C ecra(U8G2_R0, U8X8_PIN_NONE, P_SCL, P_SDA);
Preferences memoria;
WebServer web(80);

Papel papel = SEM_PAPEL;
uint8_t chave[16];
bool temChave = false;
uint16_t nome = 0;
char senha[9] = "";

SemaphoreHandle_t trinco;                 // protege barco e terra
Barco barco;
Terra terra;
volatile bool bancadaTerra = false, encravar = false;
volatile int erroRadio = 0;

struct Trinco {
  Trinco() { xSemaphoreTake(trinco, portMAX_DELAY); }
  ~Trinco() { xSemaphoreGive(trinco); }
};

// ---------------------------------------------------------- tarefa do radio --
int ligaRadio() {
  ConfigLoRa_t c;                         // 125 kHz e palavra de rede privada, de origem
  c.frequency = FREQ_HZ;
  c.spreadingFactor = 7;
  c.codingRate = 5;
  c.power = 14;
  int e = radio.begin(c);
  if (e == RADIOLIB_ERR_NONE) e = radio.setCRC(true);
  if (e == RADIOLIB_ERR_NONE) e = radio.startReceive();
  return e;
}

void reles(bool fechados) {
  digitalWrite(P_CORTE_BB, fechados);
  digitalWrite(P_CORTE_EB, fechados);
  digitalWrite(P_LED, fechados);
}

void emite(uint8_t *m, size_t n) {
  int e = radio.transmit(m, n);
  const int r = radio.startReceive();
  erroRadio = e != RADIOLIB_ERR_NONE ? e : r;
}

// Abre logo; so fecha depois de 20 ms sempre fechado.
bool leInterruptor(uint32_t agora) {
  static uint32_t aberto = 0;
  if (bancadaTerra) return true;
  if (digitalRead(P_INTERRUPTOR) == HIGH) aberto = agora;
  return agora - aberto > 20;
}

void tarefaRadio(void *) {
  esp_task_wdt_add(nullptr);
  uint32_t ouvidoMs = millis();
  uint8_t m[N_MAX];
  for (;;) {
    esp_task_wdt_reset();
    while (encravar) {}                   // TEST-014: o watchdog tem de nos tirar daqui

    size_t enviar = 0;
    if (digitalRead(P_DIO0)) {            // chegou uma mensagem
      const size_t n = radio.getPacketLength();
      const int e = radio.readData(m, n < N_MAX ? n : N_MAX);
      const int sinal = (int)radio.getRSSI();
      radio.startReceive();
      if (e == RADIOLIB_ERR_NONE && n <= N_MAX) {
        const uint32_t agora = millis();
        Trinco t;
        if (papel == BARCO) {
          if (barco.recebe(m, n, sinal, agora)) {
            ouvidoMs = agora;
            if (barco.responde) enviar = barco.estado(m, true, agora);
          }
          reles(barco.fechado);           // antes de responder
        } else if (terra.recebe(m, n, sinal, agora)) {
          ouvidoMs = agora;
        }
      }
    }
    {
      const uint32_t agora = millis();
      Trinco t;
      if (papel == BARCO) {
        const bool farol = barco.tick(agora, esp_random());
        reles(barco.fechado);
        if (farol && !enviar) enviar = barco.estado(m, false, agora);
      } else {
        terra.interruptor(leInterruptor(agora), agora);
        enviar = terra.tick(agora, m);
      }
    }
    if (enviar) emite(m, enviar);

    // Um radio que se calou (pico de corrente, mau contacto) volta a arrancar.
    if (erroRadio || millis() - ouvidoMs > RADIO_MUDO_MS) {
      ouvidoMs = millis();
      erroRadio = ligaRadio();
      if (erroRadio) vTaskDelay(pdMS_TO_TICKS(200));
    }
    vTaskDelay(pdMS_TO_TICKS(2));
  }
}

// -------------------------------------------------------------------- ecra --
const char *textoMotivo(Motivo m) {
  switch (m) {
    case M_NENHUM: return "";
    case M_ARRANQUE: return "acabou de ligar";
    case M_INTERRUPTOR: return "interruptor";
    case M_PAGINA: return "ordem de terra";
    case M_SEM_RADIO: return "perdeu o radio";
    case M_ENCRAVOU: return "a placa encravou";
  }
  return "?";
}
const char *textoPi(Pi p) {
  switch (p) {
    case PI_DISARMED: return "desarmado";
    case PI_ARMED: return "ARMADO";
    case PI_NAV: return "A NAVEGAR";
    default: return "calado";
  }
}

void escreve(int y, const char *fmt, ...) {
  char t[40];
  va_list a;
  va_start(a, fmt);
  vsnprintf(t, sizeof t, fmt, a);
  va_end(a);
  ecra.drawStr(0, y, t);
}

void desenha() {
  const uint32_t agora = millis();
  ecra.clearBuffer();
  ecra.setFont(u8g2_font_7x13B_tf);
  if (papel == SEM_PAPEL || !temChave) {
    escreve(12, "SAILSAFE %04X", nome);
    ecra.setFont(u8g2_font_6x10_tf);
    escreve(32, "Por emparelhar.");
    escreve(45, "Radio desligado.");
  } else if (papel == BARCO) {
    Barco b;
    { Trinco t; b = barco; }
    escreve(12, b.fechado ? "RELES FECHADOS" : "RELES ABERTOS");
    ecra.setFont(u8g2_font_6x10_tf);
    if (b.avaria) escreve(25, "SAIDA COM DEFEITO");
    else escreve(25, "%s", b.fechado ? "motores com corrente" : textoMotivo(b.motivo));
    escreve(38, b.ligado(agora) ? "Terra: %d dBm" : "Terra: nao ouco", b.rssi);
    escreve(50, "Pi: %s", textoPi(b.piAgora(agora)));
    escreve(63, "BARCO %04X%s", nome, b.bancada ? " BANCADA" : "");
  } else {
    Terra x;
    { Trinco t; x = terra; }
    if (x.ligado(agora)) escreve(12, x.fechado ? "MOTORES LIGADOS" : "MOTORES CORTADOS");
    else escreve(12, x.soOuve(agora) ? "A LIGAR..." : "SEM BARCO");
    ecra.setFont(u8g2_font_6x10_tf);
    if (x.ligado(agora)) escreve(25, "Sinal %d / %d%s", x.rssi, x.rssiBarco, x.interruptorFechado ? "" : " CORTE");
    else if (!x.interruptorFechado) escreve(25, "Interruptor em corte");
    escreve(38, "Wi-Fi SAILSAFE");
    escreve(50, "Senha %s", senha);
    escreve(63, bancadaTerra ? "192.168.4.1 BANCADA" : "192.168.4.1");
  }
  if (erroRadio && papel != SEM_PAPEL) {
    ecra.setDrawColor(0);
    ecra.drawBox(0, 53, 128, 11);
    ecra.setDrawColor(1);
    escreve(63, "ERRO NO RADIO %d", (int)erroRadio);
  }
  ecra.sendBuffer();
}

// ------------------------------------------------------------------ pagina --
bool pedidoNosso() {
  // Outra pagina aberta no telemovel nao consegue por este cabecalho.
  if (web.hasHeader("X-Sailsafe")) return true;
  web.send(403, "text/plain", "");
  return false;
}

void responde(int r, int id = 0) {
  char t[32];
  snprintf(t, sizeof t, "{\"r\":%d,\"id\":%d}", r, id);
  web.send(200, "application/json", t);
}

void mandaEstado() {
  const uint32_t agora = millis();
  Terra x;
  { Trinco t; x = terra; }
  char s[700];
  snprintf(s, sizeof s,
           "{\"lig\":%d,\"chave\":%d,\"seguir\":%d,\"pend\":%d,\"fechado\":%d,\"motivo\":%d,\"ack\":%d,\"pi\":%d,"
           "\"banc\":%d,\"bancT\":%d,\"rssi\":%d,\"rssiB\":%d,\"gps\":%d,\"lat\":%ld,\"lon\":%ld,\"rumo\":%d,"
           "\"vel\":%d,\"v\":[%d,%d,%d],\"erro\":%d,\"cortes\":%lu,\"rota\":%u,\"n\":%d,\"envio\":%d,\"rotaB\":%u,"
           "\"passo\":%d,\"fim\":%d,\"sim\":%d,\"ordV\":%d,\"ordR\":%d,\"casa\":%d,\"clat\":%ld,\"clon\":%ld}",
           x.ligado(agora) ? 2 : x.soOuve(agora) ? 1 : 0, x.interruptorFechado, x.seguir, x.pedidoId != 0, x.fechado,
           x.motivo, x.ack, x.pi, x.bancada, (int)bancadaTerra, x.rssi, x.rssiBarco, x.nav.gps, (long)x.nav.lat,
           (long)x.nav.lon, x.nav.rumo == 0xFFFF ? -1 : (int)x.nav.rumo, x.nav.vel == 255 ? -1 : (int)x.nav.vel,
           x.nav.volts[0], x.nav.volts[1], x.nav.volts[2], (int)erroRadio,
           (unsigned long)x.cortes, x.rota.id, x.rota.n, x.proximo, x.nav.rota, x.nav.passo, x.nav.chegou, x.nav.sim,
           x.vista, x.ordemR, x.nav.casa, (long)x.nav.casaLat, (long)x.nav.casaLon);
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "application/json", s);
}

// A rota vai e vem no mesmo formato: "fim;lat,lon;lat,lon". Ver leRota().
void mandaRota() {
  Rota r;
  { Trinco t; r = terra.rota; }
  String s;
  s.reserve(16 + 26 * r.n);
  if (r.id) {
    s += r.fim;
    for (int i = 0; i < r.n; i++) {
      s += ';';
      s += r.lat[i];
      s += ',';
      s += r.lon[i];
    }
  }
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "text/plain", s);
}

// O contorno da agua, feito em casa com website/mapa.html. A placa so o guarda:
// quem o entende e a pagina. Gravar na memoria pode parar a placa umas dezenas
// de milissegundos, e por isso nao se faz com os motores ligados.
constexpr size_t MAPA_MAX = 40000;
void guardaMapa() {
  if (!pedidoNosso()) return;
  bool ligados;
  { Trinco t; ligados = terra.seguir || terra.fechado; }
  const String &m = web.arg("plain");
  if (ligados) return responde(6);
  if (m.length() < 8 || m.length() > MAPA_MAX || !m.startsWith("SM1")) return responde(7);
  File f = LittleFS.open("/mapa.txt", "w");
  const bool bem = f && f.print(m) == m.length();
  f.close();
  if (!bem) LittleFS.remove("/mapa.txt");
  responde(bem ? 0 : 8);
}

void ligaPagina() {
  static const char *cabecalhos[] = {"X-Sailsafe"};
  WiFi.mode(WIFI_AP);
  WiFi.softAP("SAILSAFE", senha, 1, 0, 2);
  web.collectHeaders(cabecalhos, 1);
  web.on("/", HTTP_GET, [] { web.send_P(200, "text/html; charset=utf-8", PAGINA); });
  web.on("/estado", HTTP_GET, mandaEstado);
  web.on("/cortar", HTTP_POST, [] {
    if (!pedidoNosso()) return;
    { Trinco t; terra.cortar(millis()); }
    responde(0);
  });
  web.on("/ligar", HTTP_POST, [] {
    if (!pedidoNosso()) return;
    const uint32_t visto = strtoul(web.arg("c").c_str(), nullptr, 10);
    int r = L_ANTIGA;
    if (web.hasArg("c")) { Trinco t; r = terra.ligar(millis(), visto); }
    responde(r);
  });
  web.on("/rota", HTTP_GET, mandaRota);
  web.on("/rota", HTTP_POST, [] {
    if (!pedidoNosso()) return;
    Rota r;
    r.limpa();
    int e = 7;
    const String &corpo = web.arg("plain");
    if (corpo.length() < 900 && leRota(corpo.c_str(), r)) { Trinco t; e = terra.poeRota(r, millis()); }
    responde(e, r.id);
  });
  web.on("/ordem", HTTP_POST, [] {
    if (!pedidoNosso()) return;
    const int o = web.arg("t").toInt();
    const uint32_t visto = strtoul(web.arg("c").c_str(), nullptr, 10);
    int e = 7, id = 0;
    if (o >= O_COMECAR && o <= O_PARAR && web.hasArg("c")) {
      Trinco t;
      e = terra.ordem((Ordem)o, millis(), visto);
      id = terra.ordemId;
    }
    responde(e, id);
  });
  web.on("/mapa", HTTP_GET, [] {
    File f = LittleFS.open("/mapa.txt", "r");
    web.sendHeader("Cache-Control", "no-store");
    if (!f) return web.send(200, "text/plain", "");
    web.streamFile(f, "text/plain");
    f.close();
  });
  web.on("/mapa", HTTP_POST, guardaMapa);
  web.onNotFound([] { web.send(404, "text/plain", ""); });
  web.begin();
}

// ------------------------------------------------------------------- serie --
// Do Pi, pelo menos uma vez por segundo. So o estado e obrigatorio:
//   PI,DISARMED,38.7223340,-9.1393366,270,1.4,11.8,11.9,12.1,...
// e a seguir: rota, passo, chegou, sim, ordem, resposta, casa (lat, lon).
bool lePi(char *linha) {
  char *campo[17] = {nullptr};
  int n = 0;
  for (char *p = linha; p && n < 17; n++) {
    campo[n] = p;
    p = strchr(p, ',');
    if (p) *p++ = 0;
  }
  if (n < 2 || strcmp(campo[0], "PI")) return false;
  Pi p;
  if (!strcmp(campo[1], "DISARMED")) p = PI_DISARMED;
  else if (!strcmp(campo[1], "ARMED")) p = PI_ARMED;
  else if (!strcmp(campo[1], "NAV")) p = PI_NAV;
  else return false;
  auto ha = [&](int i) { return i < n && campo[i][0]; };
  Navegacao v;
  v.limpa();
  if (ha(2) && ha(3)) {
    const double la = atof(campo[2]), lo = atof(campo[3]);
    if (fabs(la) <= 90 && fabs(lo) <= 180 && (la != 0 || lo != 0)) {
      v.gps = true;
      v.lat = (int32_t)lround(la * 1e7);
      v.lon = (int32_t)lround(lo * 1e7);
    }
  }
  if (ha(4)) v.rumo = (uint16_t)(((int)lround(atof(campo[4])) % 360 + 360) % 360);
  if (ha(5)) v.vel = (uint8_t)constrain(lround(atof(campo[5]) * 10), 0L, 254L);
  for (int i = 0; i < 3; i++)
    if (ha(6 + i)) v.volts[i] = (uint8_t)constrain(lround(atof(campo[6 + i]) * 10), 0L, 255L);
  if (ha(9)) v.rota = (uint16_t)strtoul(campo[9], nullptr, 10);
  if (ha(10)) v.passo = (uint8_t)constrain(atol(campo[10]), 0L, 2L * MAX_PONTOS);
  v.chegou = ha(11) && atoi(campo[11]);
  v.sim = ha(12) && atoi(campo[12]);
  if (ha(13)) v.ordem = strtoul(campo[13], nullptr, 10);
  if (ha(14)) v.resposta = (uint8_t)constrain(atol(campo[14]), 0L, 14L);
  if (ha(15) && ha(16)) {
    v.casa = true;
    v.casaLat = (int32_t)lround(atof(campo[15]) * 1e7);
    v.casaLon = (int32_t)lround(atof(campo[16]) * 1e7);
  }
  Trinco t;
  barco.piDiz(p, v, millis());
  return true;
}

void sonda() {
  // Le cada pino livre com a resistencia interna para baixo e para cima.
  // "baixo 1" quer dizer que ha algo na placa a puxa-lo para cima: nao serve para reles.
  for (int p : {2, 4, 12, 13, 14, 15}) {
    pinMode(p, INPUT_PULLDOWN);
    delay(5);
    const int b = digitalRead(p);
    pinMode(p, INPUT_PULLUP);
    delay(5);
    const int c = digitalRead(p);
    pinMode(p, INPUT);
    Serial.printf("SONDA pino %d  baixo %d  cima %d\n", p, b, c);
  }
}

void guardaEReinicia() {
  Serial.println("OK a reiniciar");
  Serial.flush();
  delay(100);
  ESP.restart();
}

void comando(char *l) {
  if (papel == BARCO && !strncmp(l, "PI,", 3)) {
    if (!lePi(l)) Serial.println("ERRO linha do Pi");
    return;
  }
  bool ligados;
  { Trinco t; ligados = (papel == BARCO && barco.fechado) || (papel == TERRA && terra.seguir); }
  if (!strncmp(l, "CHAVE ", 6) && !ligados) {
    uint8_t k[16];
    if (strlen(l + 6) != 32) { Serial.println("ERRO chave"); return; }
    for (int i = 0; i < 16; i++) {
      const char h[3] = {l[6 + 2 * i], l[7 + 2 * i], 0};
      char *fim;
      k[i] = (uint8_t)strtol(h, &fim, 16);
      if (*fim) { Serial.println("ERRO chave"); return; }
    }
    if (memoria.putBytes("chave", k, 16) != 16) { Serial.println("ERRO a gravar"); return; }
    Serial.println("OK chave");
  } else if (!strcmp(l, "PAPEL BARCO") && !ligados) {
    memoria.putUChar("papel", BARCO);
    guardaEReinicia();
  } else if (!strcmp(l, "PAPEL TERRA") && !ligados) {
    memoria.putUChar("papel", TERRA);
    guardaEReinicia();
  } else if (!strcmp(l, "SONDA") && papel == SEM_PAPEL) {
    sonda();
  } else if (!strcmp(l, "BANCADA")) {
    // So ate a placa reiniciar. No barco dispensa o Pi; em terra, o interruptor.
    if (papel == BARCO) { Trinco t; barco.bancada = true; }
    if (papel == TERRA) bancadaTerra = true;
    Serial.println("OK BANCADA");
  } else if (!strcmp(l, "ENCRAVA") && (barco.bancada || bancadaTerra)) {
    encravar = true;
  } else if (papel == TERRA && !strcmp(l, "CORTAR")) {
    { Trinco t; terra.cortar(millis()); }
    Serial.println("OK cortar");
  } else if (papel == TERRA && !strcmp(l, "LIGAR")) {
    int r;
    { Trinco t; r = terra.ligar(millis(), terra.cortes); }
    Serial.printf("OK ligar %d\n", r);
  } else if (*l) {
    Serial.println("ERRO comando");
  }
}

void leSerie() {
  static char l[200];
  static size_t n = 0;
  static bool longa = false;
  while (Serial.available()) {
    const char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      l[n] = 0;
      if (!longa) comando(l);
      n = 0;
      longa = false;
    } else if (n < sizeof l - 1) {
      l[n++] = c;
    } else {
      longa = true;                       // linha comprida de mais: deitar fora inteira
    }
  }
}

// Uma linha por segundo, e logo que o corte muda. No barco e o Pi que a le.
void conta() {
  static uint32_t proxima = 0;
  static int antes = -1;
  const uint32_t agora = millis();
  if (papel == BARCO) {
    Barco b;
    { Trinco t; b = barco; }
    const int e = b.fechado | b.motivo << 1 | b.pedido << 4 | b.ligado(agora) << 8;
    if (e == antes && (int32_t)(agora - proxima) < 0) return;
    antes = e;
    Serial.printf("BARCO,%lu,lig=%d,reles=%d,motivo=%d,pedido=%d,pi=%d,sinal=%d,seq=%lu,banc=%d,erro=%d\n",
                  (unsigned long)agora, b.ligado(agora), b.fechado, b.motivo, b.pedido, b.piAgora(agora), b.rssi,
                  (unsigned long)b.seq, b.bancada, (int)erroRadio);
  } else if (papel == TERRA) {
    Terra x;
    { Trinco t; x = terra; }
    const int e = x.fechado | x.seguir << 1 | x.motivo << 2 | x.ack << 5 | x.ligado(agora) << 9 | x.interruptorFechado << 10;
    if (e == antes && (int32_t)(agora - proxima) < 0) return;
    antes = e;
    Serial.printf("TERRA,%lu,lig=%d,seguir=%d,reles=%d,motivo=%d,ack=%d,pi=%d,inter=%d,sinal=%d/%d,env=%lu,resp=%lu,erro=%d\n",
                  (unsigned long)agora, x.ligado(agora), x.seguir, x.fechado, x.motivo, x.ack, x.pi,
                  x.interruptorFechado, x.rssi, x.rssiBarco, (unsigned long)x.enviadas, (unsigned long)x.respostas,
                  (int)erroRadio);
  }
  proxima = agora + 1000;
}

// Entrega ao Pi a rota e as ordens, e repete ate ele dizer que as tem.
void entrega() {
  static uint32_t rotaEm = 0, ordemEm = 0;
  if (papel != BARCO) return;
  const uint32_t agora = millis();
  Barco b;
  { Trinco t; b = barco; }
  if (b.piAgora(agora) == PI_CALADO) return;
  if (b.rotaPorEntregar() && (int32_t)(agora - rotaEm) >= 0) {
    rotaEm = agora + 2000;
    Serial.printf("ROTA,%u,%d,%d", b.rota.id, b.rota.n, b.rota.fim);
    for (int i = 0; i < b.rota.n; i++) Serial.printf(",%ld,%ld", (long)b.rota.lat[i], (long)b.rota.lon[i]);
    Serial.println();
  }
  if (b.ordemPorEntregar(agora) && (int32_t)(agora - ordemEm) >= 0) {
    ordemEm = agora + 300;
    Serial.printf("ORDEM,%lu,%d,%u\n", (unsigned long)b.senhaOrdem(), b.ordemTipo, b.ordemRota);
  }
}

// ---------------------------------------------------------------- arranque --
void setup() {
  // Antes de tudo: as saidas a zero. Se um pino ficar em cima com a
  // resistencia interna a puxar para baixo, ha um defeito e nao se liga nada.
  bool avaria = false;
  memoria.begin("sailsafe", false);
  papel = (Papel)memoria.getUChar("papel", SEM_PAPEL);
  if (papel == BARCO) {
    for (int p : {P_CORTE_BB, P_CORTE_EB}) {
      pinMode(p, INPUT_PULLDOWN);
      delay(5);
      avaria |= digitalRead(p) == HIGH;
      digitalWrite(p, LOW);
      pinMode(p, OUTPUT);
      digitalWrite(p, LOW);
    }
  } else if (papel == TERRA) {
    pinMode(P_INTERRUPTOR, INPUT_PULLUP);
  }
  pinMode(P_LED, OUTPUT);
  digitalWrite(P_LED, LOW);

  Serial.setRxBufferSize(512);
  Serial.begin(115200);
  nome = (uint16_t)(ESP.getEfuseMac() >> 32);
  temChave = memoria.getBytes("chave", chave, 16) == 16;
  trinco = xSemaphoreCreateMutex();

  const esp_reset_reason_t r = esp_reset_reason();
  const bool encravou = r == ESP_RST_TASK_WDT || r == ESP_RST_INT_WDT || r == ESP_RST_WDT || r == ESP_RST_PANIC;

  // O nome da chave deixa ver que as duas tem a mesma, sem a mostrar.
  const unsigned marca = temChave ? (unsigned)(sipHash(chave, (const uint8_t *)"marca", 5) & 0xFFFF) : 0;
  Serial.printf("\nSAILSAFE radio, placa %04X, papel %s, chave %04X, arranque %d, saidas %s\n", nome,
                papel == BARCO ? "BARCO" : papel == TERRA ? "TERRA" : "NENHUM", marca, (int)r, avaria ? "COM DEFEITO" : "ok");

  ecra.begin();
  Wire.setTimeOut(50);

  if (papel != SEM_PAPEL && temChave) {
    const uint32_t agora = millis();
    if (papel == BARCO) {
      // A sessao nunca se repete: contador gravado, mais 16 bits ao acaso.
      const uint32_t n = memoria.getUInt("arranques", 0) + 1;
      memoria.putUInt("arranques", n);
      barco.begin(chave, n << 16 | (esp_random() & 0xFFFF), agora, encravou);
      barco.avaria = avaria;
    } else {
      terra.begin(chave, agora);
      static const char letras[] = "abcdefghjkmnpqrstuvwxyz23456789";
      uint64_t s = sipHash(chave, (const uint8_t *)"wifi", 4);
      for (int i = 0; i < 8; i++, s /= 31) senha[i] = letras[s % 31];
      LittleFS.begin(true);               // da primeira vez, prepara a memoria
      ligaPagina();
    }
    SPI.begin(P_SCK, P_MISO, P_MOSI, P_CS);
    erroRadio = ligaRadio();
    Serial.printf("radio: %d\n", (int)erroRadio);

    const esp_task_wdt_config_t w = {.timeout_ms = WDT_MS, .idle_core_mask = 0, .trigger_panic = true};
    if (esp_task_wdt_reconfigure(&w) != ESP_OK) esp_task_wdt_init(&w);
    xTaskCreatePinnedToCore(tarefaRadio, "radio", 6144, nullptr, 10, nullptr, 1);
  }
}

void loop() {
  static uint32_t desenhoEm = 0;
  leSerie();
  conta();
  entrega();
  if (papel == TERRA && temChave) web.handleClient();
  if (millis() - desenhoEm >= 300) {
    desenhoEm = millis();
    desenha();
  }
  delay(2);
}
