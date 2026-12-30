// SAILSAFE - corte a distancia: decisao e mensagens, sem dependencias do Arduino.
//
// Como no motor_safety.h, aqui esta so a LOGICA. O radio.ino trata do radio,
// dos pinos, do ecra e da pagina, e chama isto. Assim testa-se num PC, com as
// duas pontas e um radio a fingir que perde mensagens:
//   software/radio/tests/test_corte.cpp
//
// -------------------------------------------------------------------------
// REGRAS (docs/Camara_radio_corte_v1.md, seccao 4)
//
// 1. Os reles nascem abertos e so fecham com uma ordem LIGAR nova, dada em
//    terra, e com o Raspberry Pi a dizer que esta DISARMED.
// 2. Abrem com uma ordem de corte, ou 2,8 s depois da ultima mensagem valida.
// 3. Depois de abrirem, nenhuma mensagem de rotina os volta a fechar. Voltar a
//    ter radio nao chega: e preciso carregar outra vez em LIGAR.
// 4. A terra deixa de mandar SEGUIR se deixar de ouvir as respostas. Sem isto,
//    um barco que ouve mas nao se faz ouvir ficava ligado as escuras.
//
// QUEM FALA
//
// So a terra toma a iniciativa; o barco responde. A excecao e o farol: um
// barco que nao ouve ninguem anuncia-se de vez em quando, com os reles ja
// abertos. No ensaio de 29-12, com as duas a falar quando queriam, perdeu-se
// uma mensagem por falarem ao mesmo tempo.
//
// Com os motores ligados a terra fala a cada 0,6 s, para serem precisas quatro
// mensagens perdidas de seguida ate a regra 2 cortar. O barco so responde a uma
// em cada duas (F_CALADO), porque a resposta e comprida e a lei da 10 % do tempo
// de emissao a cada um. Se uma resposta falhar, a terra volta a pedi-la logo.
//
// ROTA E ORDENS
//
// A rota vai um ponto de cada vez, a boleia do batimento, e a resposta do
// barco a esse batimento confirma o ponto. As ordens (comecar, voltar, parar)
// vao da mesma maneira. A placa so as entrega ao Pi: quem decide se navega, e
// diz porque nao, e o main.py. Nada disto fecha um rele, e um corte vai sempre
// a frente.
//
// REPETICOES
//
// Qualquer pessoa pode gravar uma mensagem e emiti-la mais tarde. O codigo no
// fim de cada mensagem cobre a chave, o numero de sequencia e a SESSAO, que
// muda sempre que a placa do barco arranca. Uma mensagem gravada so servia uma
// vez, na sessao dela, e essa vez ja passou.
// -------------------------------------------------------------------------

#ifndef SAILSAFE_CORTE_H
#define SAILSAFE_CORTE_H

#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

namespace corte {

const uint32_t SEM_RADIO_MS = 2800;    // abre antes dos 3 s prometidos
const uint32_t BATIMENTO_MS = 1000;
const uint32_t LIGADO_MS = 600;         // com os motores ligados: ver QUEM FALA
const uint32_t URGENTE_MS = 250;       // repeticao de um corte por confirmar
const uint32_t SEM_ECO_MS = 4000;      // a terra desiste de mandar SEGUIR
const uint32_t LIGACAO_MS = 2500;      // para mostrar "ligado"
const uint32_t PEDIDO_MS = 3000;       // vida de uma ordem LIGAR
const uint32_t PI_CALADO_MS = 2000;
const uint32_t FAROL_MS = 2000;
const uint32_t ROTA_MS = 400;           // entre pontos, enquanto a rota sobe
const int CASA_CADA = 5;                // uma em cada 5 respostas leva a casa em vez da posicao

// ------------------------------------------------------------- SipHash-2-4 --
// Codigo de autenticacao de 64 bits feito para mensagens curtas. Pequeno o
// bastante para se conferir com os vetores publicados pelos autores.
inline uint64_t roda(uint64_t x, int b) { return (x << b) | (x >> (64 - b)); }

inline uint64_t le64(const uint8_t *p) {
  uint64_t v = 0;
  for (int i = 7; i >= 0; i--) v = (v << 8) | p[i];
  return v;
}

inline void sipVolta(uint64_t v[4]) {
  v[0] += v[1]; v[1] = roda(v[1], 13); v[1] ^= v[0]; v[0] = roda(v[0], 32);
  v[2] += v[3]; v[3] = roda(v[3], 16); v[3] ^= v[2];
  v[0] += v[3]; v[3] = roda(v[3], 21); v[3] ^= v[0];
  v[2] += v[1]; v[1] = roda(v[1], 17); v[1] ^= v[2]; v[2] = roda(v[2], 32);
}

inline uint64_t sipHash(const uint8_t chave[16], const uint8_t *m, size_t n) {
  const uint64_t k0 = le64(chave), k1 = le64(chave + 8);
  uint64_t v[4] = {k0 ^ 0x736f6d6570736575ULL, k1 ^ 0x646f72616e646f6dULL,
                   k0 ^ 0x6c7967656e657261ULL, k1 ^ 0x7465646279746573ULL};
  size_t i = 0;
  for (; i + 8 <= n; i += 8) {
    const uint64_t w = le64(m + i);
    v[3] ^= w;
    sipVolta(v); sipVolta(v);
    v[0] ^= w;
  }
  uint64_t w = (uint64_t)(n & 0xff) << 56;
  for (size_t j = 0; i + j < n; j++) w |= (uint64_t)m[i + j] << (8 * j);
  v[3] ^= w;
  sipVolta(v); sipVolta(v);
  v[0] ^= w;
  v[2] ^= 0xff;
  for (int j = 0; j < 4; j++) sipVolta(v);
  return v[0] ^ v[1] ^ v[2] ^ v[3];
}

// --------------------------------------------------------------- mensagens --
const uint8_t T_BATIMENTO = 0x54;      // 'T', terra -> barco
const uint8_t T_ESTADO = 0x42;         // 'B', barco -> terra
const size_t N_BATIMENTO = 14;
const size_t N_ORDEM = 18;             // batimento com uma ordem
const size_t N_PONTO = 27;             // batimento com um ponto da rota
const size_t N_ESTADO = 39;
const size_t N_MAX = 40;

enum { F_SEGUIR = 1, F_INTERRUPTOR = 2, F_LIGAR = 4, F_CALADO = 8 };         // terra -> barco
enum { E_FECHADO = 1, E_RESPOSTA = 2, E_BANCADA = 4, E_GPS = 64, E_CASA = 128 };   // barco -> terra

enum Pi { PI_CALADO = 0, PI_DISARMED = 1, PI_ARMED = 2, PI_NAV = 3 };

enum Motivo {
  M_NENHUM = 0,          // reles fechados
  M_ARRANQUE = 1,
  M_INTERRUPTOR = 2,     // interruptor fisico de terra
  M_PAGINA = 3,          // botao CORTAR, ou a terra desistiu
  M_SEM_RADIO = 4,
  M_ENCRAVOU = 5         // arranque depois de o watchdog reiniciar a placa
};

enum Pedido {
  P_NENHUM = 0,
  P_ACEITE = 1,
  P_PI_CALADO = 2,
  P_PI_ARMADO = 3,
  P_CORTE_ATIVO = 4,
  P_AVARIA = 5           // uma saida de rele esta a ser puxada para cima
};

enum Ordem { O_COMECAR = 1, O_VOLTAR = 2, O_PARAR = 3 };

// O que o Pi respondeu a ultima ordem. Os mesmos numeros em control/mission.py.
enum Resposta {
  R_ESPERA = 0,
  R_ACEITE = 1,
  R_SEM_ROTA = 2,
  R_SEM_RUMO = 3,
  R_RELES = 4,
  R_SEM_ESP32 = 5,
  R_SEM_GPS = 6,
  R_SEM_CASA = 7,
  R_LONGE = 8,
  R_TRAVA = 9,
  R_A_NAVEGAR = 10,
  R_SEM_PI = 15          // esta e da placa: o Pi nao respondeu
};

inline void poe32(uint8_t *p, uint32_t v) {
  for (int i = 0; i < 4; i++) p[i] = (uint8_t)(v >> (8 * i));
}
inline uint32_t tira32(const uint8_t *p) {
  return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

// O codigo cobre a mensagem e a sessao. Os 8 bytes ficam no fim.
inline uint64_t codigo(const uint8_t chave[16], const uint8_t *m, size_t n, uint32_t sessao) {
  uint8_t t[N_MAX + 4];
  memcpy(t, m, n);
  poe32(t + n, sessao);
  return sipHash(chave, t, n + 4);
}
inline void assina(const uint8_t chave[16], uint8_t *m, size_t total, uint32_t sessao) {
  const uint64_t c = codigo(chave, m, total - 8, sessao);
  poe32(m + total - 8, (uint32_t)c);
  poe32(m + total - 4, (uint32_t)(c >> 32));
}
inline bool confere(const uint8_t chave[16], const uint8_t *m, size_t total, uint32_t sessao) {
  return le64(m + total - 8) == codigo(chave, m, total - 8, sessao);
}

// -------------------------------------------------------------------- rota --
const uint8_t MAX_PONTOS = 30;
enum Fim { FIM_VOLTA = 0, FIM_FICA = 1 };      // voltar pelos mesmos pontos, ou parar no ultimo

struct Rota {
  uint8_t n, fim;
  int32_t lat[MAX_PONTOS], lon[MAX_PONTOS];
  uint16_t id;                 // 0 = nao ha rota

  void limpa() { memset(this, 0, sizeof *this); }

  static uint16_t crc(uint16_t c, uint8_t b) {
    c ^= (uint16_t)(b << 8);
    for (int i = 0; i < 8; i++) c = (uint16_t)(c & 0x8000 ? c << 1 ^ 0x1021 : c << 1);
    return c;
  }
  // O nome da rota sai do conteudo: se um ponto mudar, muda o nome. Assim "o
  // barco tem esta rota" quer dizer esta mesmo. Igual ao crc_hqx do Python.
  uint16_t conta() const {
    uint16_t c = crc(crc(0xFFFF, fim), n);
    for (int i = 0; i < n; i++) {
      uint8_t p[8];
      poe32(p, (uint32_t)lat[i]);
      poe32(p + 4, (uint32_t)lon[i]);
      for (int j = 0; j < 8; j++) c = crc(c, p[j]);
    }
    return c ? c : 1;
  }
};

// "fim;lat,lon;lat,lon", em graus x 1e7. Ou fica inteira, ou nao fica nada.
inline bool leRota(const char *t, Rota &r) {
  Rota x;
  x.limpa();
  char *f;
  const long fim = strtol(t, &f, 10);
  if (f == t || (fim != FIM_VOLTA && fim != FIM_FICA)) return false;
  x.fim = (uint8_t)fim;
  while (*f) {
    if (*f != ';' || x.n >= MAX_PONTOS) return false;
    const char *p = f + 1;
    const long long la = strtoll(p, &f, 10);
    if (f == p || *f != ',') return false;
    p = f + 1;
    const long long lo = strtoll(p, &f, 10);
    if (f == p || la > 900000000 || la < -900000000 || lo > 1800000000 || lo < -1800000000) return false;
    x.lat[x.n] = (int32_t)la;
    x.lon[x.n++] = (int32_t)lo;
  }
  if (!x.n) return false;
  x.id = x.conta();
  r = x;
  return true;
}

// O que o Pi conta ao barco e segue para a pagina.
struct Navegacao {
  bool gps;
  int32_t lat, lon;            // graus x 1e7
  uint16_t rumo;               // graus; 0xFFFF = nao se sabe
  uint8_t vel;                 // dm/s; 255 = nao se sabe
  uint8_t volts[3];            // 0,1 V: bombordo, estibordo, eletronica; 0 = nao se sabe
  bool casa;                   // ponto de regresso, gravado pelo Pi
  int32_t casaLat, casaLon;
  uint16_t rota;               // a que o Pi tem guardada; 0 = nenhuma
  uint8_t passo;               // para onde vai: 0 = primeiro ponto; de n em diante, a volta
  bool chegou, sim;            // rota acabada; o Pi esta em simulacao
  uint32_t ordem;              // a que ordem responde (ver Barco::senhaOrdem)
  uint8_t resposta;
  void limpa() {
    gps = casa = chegou = sim = false;
    lat = lon = casaLat = casaLon = 0;
    rota = 0;
    passo = resposta = 0;
    ordem = 0;
    rumo = 0xFFFF;
    vel = 255;
    volts[0] = volts[1] = volts[2] = 0;
  }
};

// ------------------------------------------------------------------- barco --
struct Barco {
  uint8_t chave[16];
  uint32_t sessao, seq;
  bool fechado, bancada, avaria;
  Motivo motivo;
  bool responde;               // a ultima mensagem valida pede resposta
  bool ouviu;                  // ja houve uma mensagem valida nesta sessao
  uint32_t ultimaMs, piMs, farolMs;
  Pi pi;
  bool piFalou;
  uint8_t pedidoId;
  Pedido pedido;
  int8_t rssi;
  Navegacao nav;
  Rota aChegar, rota;          // a que esta a subir, e a ultima completa
  uint32_t tenho;              // pontos ja recebidos, um bit cada
  uint8_t ordemId, ordemTipo, ordemR;       // ordemR: o que o Pi respondeu
  uint16_t ordemRota;
  uint32_t ordemMs;

  void begin(const uint8_t k[16], uint32_t s, uint32_t agora, bool encravou = false) {
    memcpy(chave, k, 16);
    sessao = s;
    seq = 0;
    fechado = bancada = avaria = responde = ouviu = piFalou = false;
    motivo = encravou ? M_ENCRAVOU : M_ARRANQUE;
    ultimaMs = piMs = agora;
    farolMs = agora + 500;
    pi = PI_CALADO;
    pedidoId = 0;
    pedido = P_NENHUM;
    rssi = 0;
    nav.limpa();
    aChegar.limpa();
    rota.limpa();
    tenho = 0;
    ordemId = ordemTipo = ordemR = 0;
    ordemRota = 0;
    ordemMs = agora;
  }

  void abre(Motivo m) {
    if (fechado) {
      motivo = m;
      if (ordemR == R_ESPERA) ordemTipo = 0;      // um corte leva a frente a ordem por entregar
    }
    fechado = false;
  }

  // Muda a cada arranque da placa, para o Pi nao confundir duas ordens com o mesmo numero.
  uint32_t senhaOrdem() const { return sessao << 4 | ordemId; }
  bool ordemPorEntregar(uint32_t agora) const {
    return ordemId && ordemTipo && ordemR == R_ESPERA && agora - ordemMs <= PEDIDO_MS;
  }
  bool rotaPorEntregar() const { return rota.id && nav.rota != rota.id; }

  void recebePonto(const uint8_t *m) {
    const uint16_t id = (uint16_t)(m[6] | m[7] << 8);
    const uint8_t i = m[8], n = m[9], fim = m[10];
    if (!id || !n || n > MAX_PONTOS || i >= n) return;
    if (id != aChegar.id || n != aChegar.n || fim != aChegar.fim) {
      aChegar.limpa();
      aChegar.id = id;
      aChegar.n = n;
      aChegar.fim = fim;
      tenho = 0;
    }
    aChegar.lat[i] = (int32_t)tira32(m + 11);
    aChegar.lon[i] = (int32_t)tira32(m + 15);
    tenho |= 1UL << i;
    if (tenho == (1UL << n) - 1 && aChegar.conta() == id) rota = aChegar;
  }

  void piDiz(Pi estado, const Navegacao &n, uint32_t agora) {
    pi = estado;
    nav = n;
    if (ordemId && n.ordem == senhaOrdem()) ordemR = n.resposta;
    piMs = agora;
    piFalou = true;
  }
  Pi piAgora(uint32_t agora) const {
    return piFalou && agora - piMs <= PI_CALADO_MS ? pi : PI_CALADO;
  }

  bool ligado(uint32_t agora) const { return ouviu && agora - ultimaMs <= SEM_RADIO_MS; }

  // Chamado a cada volta. Devolve true quando esta na altura de um farol.
  bool tick(uint32_t agora, uint32_t acaso) {
    if (!ligado(agora)) abre(M_SEM_RADIO);
    if (avaria) abre(M_ARRANQUE);
    if (ligado(agora)) {
      farolMs = agora + FAROL_MS / 2;
      return false;
    }
    if ((int32_t)(agora - farolMs) < 0) return false;
    farolMs = agora + FAROL_MS + acaso % 700;
    return true;
  }

  // true = era para nos, esta certa e e nova. Se `responde`, falta responder.
  bool recebe(const uint8_t *m, size_t n, int sinal, uint32_t agora) {
    if ((n != N_BATIMENTO && n != N_ORDEM && n != N_PONTO) || m[0] != T_BATIMENTO || !confere(chave, m, n, sessao))
      return false;
    const uint32_t s = tira32(m + 1);
    if (s <= seq) return false;                    // repetida
    // Uma pausa acima do limite corta, mesmo que o tick ainda nao tenha corrido.
    if (!ligado(agora)) abre(M_SEM_RADIO);
    seq = s;
    ouviu = true;
    ultimaMs = agora;
    rssi = (int8_t)(sinal < -128 ? -128 : sinal > 0 ? 0 : sinal);

    const uint8_t f = m[5], id = f >> 4;
    if (!(f & F_SEGUIR)) abre(f & F_INTERRUPTOR ? M_INTERRUPTOR : M_PAGINA);
    if ((f & F_LIGAR) && id != 0 && id != pedidoId) {
      pedidoId = id;
      const Pi p = piAgora(agora);
      if (!(f & F_SEGUIR) || (f & F_INTERRUPTOR)) pedido = P_CORTE_ATIVO;
      else if (avaria) pedido = P_AVARIA;
      else if (!bancada && p == PI_CALADO) pedido = P_PI_CALADO;
      else if (!bancada && p != PI_DISARMED) pedido = P_PI_ARMADO;
      else {
        pedido = P_ACEITE;
        fechado = true;
        motivo = M_NENHUM;
      }
    }
    if (n == N_PONTO) recebePonto(m);
    if (n == N_ORDEM && m[7] && m[7] <= 15 && m[7] != ordemId) {
      ordemTipo = m[6];
      ordemId = m[7];
      ordemRota = (uint16_t)(m[8] | m[9] << 8);
      ordemMs = agora;
      ordemR = R_ESPERA;
    }
    responde = !(f & F_CALADO) || !fechado;        // com os reles abertos, a terra tem de saber
    return true;
  }

  size_t estado(uint8_t *m, bool resposta, uint32_t agora) const {
    const Pi p = piAgora(agora);
    const bool n = p != PI_CALADO;                 // dados velhos nao se mandam
    const bool casa = resposta && n && seq % CASA_CADA == 0;
    const bool ha = casa ? nav.casa : n;
    m[0] = T_ESTADO;
    poe32(m + 1, sessao);
    poe32(m + 5, seq);
    m[9] = (uint8_t)((fechado ? E_FECHADO : 0) | (resposta ? E_RESPOSTA : 0) | (bancada ? E_BANCADA : 0) |
                     p << 3 | (n && nav.gps ? E_GPS : 0) | (casa ? E_CASA : 0));
    m[10] = (uint8_t)motivo;
    m[11] = (uint8_t)(pedidoId | pedido << 4);
    m[12] = (uint8_t)rssi;
    poe32(m + 13, ha ? (uint32_t)(casa ? nav.casaLat : nav.lat) : 0);
    poe32(m + 17, ha ? (uint32_t)(casa ? nav.casaLon : nav.lon) : 0);
    const uint16_t r = n ? nav.rumo : 0xFFFF;
    m[21] = (uint8_t)r;
    m[22] = (uint8_t)(r >> 8);
    m[23] = n ? nav.vel : 255;
    for (int i = 0; i < 3; i++) m[24 + i] = n ? nav.volts[i] : 0;
    const uint16_t t = n ? nav.rota : 0;
    m[27] = (uint8_t)t;
    m[28] = (uint8_t)(t >> 8);
    m[29] = n ? (uint8_t)((nav.passo & 63) | (nav.sim ? 64 : 0) | (nav.chegou ? 128 : 0)) : 0;
    const bool perdida = ordemId && ordemR == R_ESPERA && !ordemPorEntregar(agora);
    m[30] = (uint8_t)(ordemId | (perdida ? (uint8_t)R_SEM_PI : ordemR) << 4);
    assina(chave, m, N_ESTADO, sessao);
    return N_ESTADO;
  }
};

// ------------------------------------------------------------------- terra --
enum Ligar { L_OK = 0, L_SEM_BARCO = 1, L_INTERRUPTOR = 2, L_ANTIGA = 3, L_SEM_ROTA = 4, L_A_NAVEGAR = 5 };

struct Terra {
  uint8_t chave[16];
  bool temSessao;
  uint32_t sessao, seq;
  bool seguir;                 // a terra quer os reles fechados
  bool interruptorFechado;     // fechado = pode andar; aberto ou fio partido = corte
  uint8_t pedidoId;            // 0 = nenhuma ordem LIGAR por entregar
  uint32_t pedidoMs;
  uint32_t envioMs, ecoMs, ouvidoMs;
  bool respondida;             // a ultima mensagem teve resposta
  bool teveEco, ouviuBarco;
  uint32_t enviadas, respostas;
  uint32_t cortes;             // sobe a cada corte; ver ligar()
  int8_t rssi;

  // ultimo estado do barco, so de respostas a mensagens nossas
  bool fechado, bancada;
  Motivo motivo;
  Pi pi;
  uint8_t ackId;
  Pedido ack;
  int8_t rssiBarco;
  Navegacao nav;

  Rota rota;                   // a que se quer que o barco tenha
  uint8_t proximo;             // pontos ja confirmados pela placa do barco
  bool levaPonto;              // a ultima mensagem levava o ponto `proximo`
  uint8_t ordemId, ordemTipo;  // ordemId 0 = nenhuma por entregar
  uint32_t ordemMs;
  uint8_t vista, ordemR;       // ultima ordem que o barco viu, e o que o Pi disse dela

  void begin(const uint8_t k[16], uint32_t agora) {
    memcpy(chave, k, 16);
    temSessao = seguir = interruptorFechado = respondida = teveEco = ouviuBarco = fechado = bancada = false;
    sessao = seq = 0;
    pedidoId = ackId = 0;
    pedidoMs = envioMs = ecoMs = ouvidoMs = agora;
    enviadas = respostas = cortes = 0;
    rssi = rssiBarco = 0;
    motivo = M_ARRANQUE;
    pi = PI_CALADO;
    ack = P_NENHUM;
    nav.limpa();
    rota.limpa();
    proximo = 0;
    levaPonto = false;
    ordemId = ordemTipo = vista = ordemR = 0;
    ordemMs = agora;
  }

  bool ligado(uint32_t agora) const { return teveEco && agora - ecoMs <= LIGACAO_MS; }
  // Ouvimos o farol do barco, mas ele nao responde ao que mandamos.
  bool soOuve(uint32_t agora) const { return !ligado(agora) && ouviuBarco && agora - ouvidoMs <= 6000; }
  // Falta o barco confirmar que abriu os reles.
  bool porConfirmar() const { return !seguir && fechado; }

  void cortar(uint32_t agora) {
    if (seguir || pedidoId) envioMs = agora;      // sai ja, sem esperar pelo proximo segundo
    seguir = false;
    pedidoId = 0;
    ordemId = 0;
    cortes++;
  }

  void interruptor(bool podeAndar, uint32_t agora) {
    if (interruptorFechado && !podeAndar) cortar(agora);
    interruptorFechado = podeAndar;
  }

  // `visto` e o numero de cortes que quem manda ligar conhecia. Um LIGAR que se
  // atrase na rede Wi-Fi e chegue depois de um CORTAR ja nao vale.
  Ligar ligar(uint32_t agora, uint32_t visto) {
    if (visto != cortes) return L_ANTIGA;
    if (!interruptorFechado) return L_INTERRUPTOR;
    if (!ligado(agora)) return L_SEM_BARCO;
    seguir = true;
    pedidoId = (uint8_t)(ackId % 15 + 1);          // sempre diferente do ultimo que o barco viu
    pedidoMs = envioMs = agora;
    return L_OK;
  }

  // Nao se troca a rota de um barco que vai a caminho.
  Ligar poeRota(const Rota &r, uint32_t agora) {
    if (ligado(agora) && pi == PI_NAV) return L_A_NAVEGAR;
    rota = r;
    proximo = 0;
    levaPonto = false;
    if (temSessao) envioMs = agora;
    return L_OK;
  }
  bool rotaPorEnviar() const { return rota.id && proximo < rota.n; }

  // Comecar so vale para a rota que esta no ecra: se o Pi tiver outra, recusa-se aqui.
  Ligar ordem(Ordem o, uint32_t agora, uint32_t visto) {
    if (visto != cortes) return L_ANTIGA;
    if (!ligado(agora)) return L_SEM_BARCO;
    if (o == O_COMECAR && (!rota.id || nav.rota != rota.id)) return L_SEM_ROTA;
    ordemTipo = o;
    ordemId = (uint8_t)(vista % 15 + 1);
    ordemMs = envioMs = agora;
    ordemR = R_ESPERA;
    return L_OK;
  }

  // Chamado a cada volta. Devolve o tamanho da mensagem a enviar, ou 0.
  size_t tick(uint32_t agora, uint8_t *m) {
    if (pedidoId && agora - pedidoMs > PEDIDO_MS) cortar(agora);
    if (seguir && agora - ecoMs > SEM_ECO_MS) cortar(agora);
    if (ordemId && agora - ordemMs > PEDIDO_MS) ordemId = 0;
    if (!temSessao || (int32_t)(agora - envioMs) < 0) return 0;
    const bool corre = porConfirmar() || pedidoId;             // corte ou LIGAR: sem mais nada em cima
    const bool leva = !corre && !ordemId && rotaPorEnviar() && ligado(agora);
    envioMs = agora + (corre || ordemId ? URGENTE_MS : leva ? ROTA_MS : BATIMENTO_MS);
    // Sem resposta, abrandar: a insistir 4 vezes por segundo passavamos os 10 % de emissao.
    if (!ligado(agora)) envioMs = agora + BATIMENTO_MS;
    const bool rotina = !corre && !ordemId && !leva && seguir && ligado(agora);
    if (rotina) envioMs = agora + LIGADO_MS;
    const bool calado = rotina && respondida;
    respondida = false;
    m[0] = T_BATIMENTO;
    poe32(m + 1, ++seq);
    m[5] = (uint8_t)((seguir && interruptorFechado ? F_SEGUIR : 0) | (interruptorFechado ? 0 : F_INTERRUPTOR) |
                     (pedidoId ? F_LIGAR | pedidoId << 4 : 0) | (calado ? F_CALADO : 0));
    size_t n = N_BATIMENTO;
    levaPonto = leva;
    if (leva) {
      n = N_PONTO;
      m[6] = (uint8_t)rota.id;
      m[7] = (uint8_t)(rota.id >> 8);
      m[8] = proximo;
      m[9] = rota.n;
      m[10] = rota.fim;
      poe32(m + 11, (uint32_t)rota.lat[proximo]);
      poe32(m + 15, (uint32_t)rota.lon[proximo]);
    } else if (!corre && ordemId) {
      const uint16_t r = ordemTipo == O_COMECAR ? rota.id : nav.rota;
      n = N_ORDEM;
      m[6] = ordemTipo;
      m[7] = ordemId;
      m[8] = (uint8_t)r;
      m[9] = (uint8_t)(r >> 8);
    }
    assina(chave, m, n, sessao);
    enviadas++;
    return n;
  }

  bool recebe(const uint8_t *m, size_t n, int sinal, uint32_t agora) {
    if (n != N_ESTADO || m[0] != T_ESTADO) return false;
    const uint32_t s = tira32(m + 1), eco = tira32(m + 5);
    if (!confere(chave, m, n, s)) return false;
    const bool resposta = m[9] & E_RESPOSTA;

    if (!resposta) {                               // farol: o barco nao nos ouve
      ouvidoMs = agora;
      ouviuBarco = true;
      if (!temSessao || s != sessao) {             // arrancou de novo
        temSessao = true;
        sessao = s;
        seq = eco;
        teveEco = false;
        proximo = 0;                               // a placa do barco esqueceu a rota
        vista = ordemR = 0;
        nav.limpa();
        cortar(agora);
        envioMs = agora + 50;
      } else if (eco > seq) {
        seq = eco;
      }
      rssi = (int8_t)(sinal < -128 ? -128 : sinal > 0 ? 0 : sinal);
      return true;
    }
    // So conta como estado atual a resposta a ultima mensagem que mandamos: uma
    // resposta velha emitida outra vez nao pode dizer "aberto" com eles fechados.
    if (!temSessao || s != sessao || eco != seq) return false;

    ecoMs = ouvidoMs = agora;
    teveEco = ouviuBarco = respondida = true;
    respostas++;
    rssi = (int8_t)(sinal < -128 ? -128 : sinal > 0 ? 0 : sinal);
    fechado = m[9] & E_FECHADO;
    bancada = m[9] & E_BANCADA;
    pi = (Pi)(m[9] >> 3 & 7);
    motivo = (Motivo)m[10];
    ackId = m[11] & 15;
    ack = (Pedido)(m[11] >> 4);
    rssiBarco = (int8_t)m[12];
    const int32_t la = (int32_t)tira32(m + 13), lo = (int32_t)tira32(m + 17);
    if (m[9] & E_CASA) {
      nav.casa = la || lo;
      nav.casaLat = la;
      nav.casaLon = lo;
      if (!(m[9] & E_GPS)) nav.gps = false;        // a posicao anterior deixou de valer
    } else {
      nav.gps = m[9] & E_GPS;
      nav.lat = la;
      nav.lon = lo;
    }
    nav.rumo = (uint16_t)(m[21] | m[22] << 8);
    nav.vel = m[23];
    for (int i = 0; i < 3; i++) nav.volts[i] = m[24 + i];
    nav.rota = (uint16_t)(m[27] | m[28] << 8);
    nav.passo = m[29] & 63;
    nav.sim = m[29] & 64;
    nav.chegou = m[29] & 128;
    vista = m[30] & 15;
    if (levaPonto && proximo < rota.n) proximo++;
    levaPonto = false;
    if (!ordemId) ordemR = m[30] >> 4;
    else if (vista == ordemId) {
      ordemId = 0;
      ordemR = m[30] >> 4;
    }

    if (pedidoId && ackId == pedidoId) pedidoId = 0;          // entregue, aceite ou recusada
    if (seguir && !fechado && !pedidoId) seguir = false;      // o barco cortou: so LIGAR repoe
    return true;
  }
};

}  // namespace corte

#endif
