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
#include <string.h>

namespace corte {

const uint32_t SEM_RADIO_MS = 2800;    // abre antes dos 3 s prometidos
const uint32_t BATIMENTO_MS = 1000;
const uint32_t URGENTE_MS = 250;       // repeticao de um corte por confirmar
const uint32_t SEM_ECO_MS = 4000;      // a terra desiste de mandar SEGUIR
const uint32_t LIGACAO_MS = 2500;      // para mostrar "ligado"
const uint32_t PEDIDO_MS = 3000;       // vida de uma ordem LIGAR
const uint32_t PI_CALADO_MS = 2000;
const uint32_t FAROL_MS = 2000;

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
const size_t N_ESTADO = 35;
const size_t N_MAX = 40;

enum { F_SEGUIR = 1, F_INTERRUPTOR = 2, F_LIGAR = 4 };         // terra -> barco
enum { E_FECHADO = 1, E_RESPOSTA = 2, E_BANCADA = 4, E_GPS = 64 };   // barco -> terra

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

// O que o Pi conta ao barco e segue para a pagina.
struct Navegacao {
  bool gps;
  int32_t lat, lon;            // graus x 1e7
  uint16_t rumo;               // graus; 0xFFFF = nao se sabe
  uint8_t vel;                 // dm/s; 255 = nao se sabe
  uint8_t volts[3];            // 0,1 V: bombordo, estibordo, eletronica; 0 = nao se sabe
  void limpa() {
    gps = false;
    lat = lon = 0;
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
  bool ouviu;                  // ja houve uma mensagem valida nesta sessao
  uint32_t ultimaMs, piMs, farolMs;
  Pi pi;
  bool piFalou;
  uint8_t pedidoId;
  Pedido pedido;
  int8_t rssi;
  Navegacao nav;

  void begin(const uint8_t k[16], uint32_t s, uint32_t agora, bool encravou = false) {
    memcpy(chave, k, 16);
    sessao = s;
    seq = 0;
    fechado = bancada = avaria = ouviu = piFalou = false;
    motivo = encravou ? M_ENCRAVOU : M_ARRANQUE;
    ultimaMs = piMs = agora;
    farolMs = agora + 500;
    pi = PI_CALADO;
    pedidoId = 0;
    pedido = P_NENHUM;
    rssi = 0;
    nav.limpa();
  }

  void abre(Motivo m) {
    if (fechado) motivo = m;
    fechado = false;
  }

  void piDiz(Pi estado, const Navegacao &n, uint32_t agora) {
    pi = estado;
    nav = n;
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

  // true = era para nos, esta certa e e nova: responder.
  bool recebe(const uint8_t *m, size_t n, int sinal, uint32_t agora) {
    if (n != N_BATIMENTO || m[0] != T_BATIMENTO || !confere(chave, m, n, sessao)) return false;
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
    return true;
  }

  size_t estado(uint8_t *m, bool resposta, uint32_t agora) const {
    const Pi p = piAgora(agora);
    const bool n = p != PI_CALADO;                 // dados velhos nao se mandam
    m[0] = T_ESTADO;
    poe32(m + 1, sessao);
    poe32(m + 5, seq);
    m[9] = (uint8_t)((fechado ? E_FECHADO : 0) | (resposta ? E_RESPOSTA : 0) | (bancada ? E_BANCADA : 0) |
                     p << 3 | (n && nav.gps ? E_GPS : 0));
    m[10] = (uint8_t)motivo;
    m[11] = (uint8_t)(pedidoId | pedido << 4);
    m[12] = (uint8_t)rssi;
    poe32(m + 13, n ? (uint32_t)nav.lat : 0);
    poe32(m + 17, n ? (uint32_t)nav.lon : 0);
    const uint16_t r = n ? nav.rumo : 0xFFFF;
    m[21] = (uint8_t)r;
    m[22] = (uint8_t)(r >> 8);
    m[23] = n ? nav.vel : 255;
    for (int i = 0; i < 3; i++) m[24 + i] = n ? nav.volts[i] : 0;
    assina(chave, m, N_ESTADO, sessao);
    return N_ESTADO;
  }
};

// ------------------------------------------------------------------- terra --
enum Ligar { L_OK = 0, L_SEM_BARCO = 1, L_INTERRUPTOR = 2, L_ANTIGA = 3 };

struct Terra {
  uint8_t chave[16];
  bool temSessao;
  uint32_t sessao, seq;
  bool seguir;                 // a terra quer os reles fechados
  bool interruptorFechado;     // fechado = pode andar; aberto ou fio partido = corte
  uint8_t pedidoId;            // 0 = nenhuma ordem LIGAR por entregar
  uint32_t pedidoMs;
  uint32_t envioMs, ecoMs, ouvidoMs;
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

  void begin(const uint8_t k[16], uint32_t agora) {
    memcpy(chave, k, 16);
    temSessao = seguir = interruptorFechado = teveEco = ouviuBarco = fechado = bancada = false;
    sessao = seq = 0;
    pedidoId = ackId = 0;
    pedidoMs = envioMs = ecoMs = ouvidoMs = agora;
    enviadas = respostas = cortes = 0;
    rssi = rssiBarco = 0;
    motivo = M_ARRANQUE;
    pi = PI_CALADO;
    ack = P_NENHUM;
    nav.limpa();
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

  // Chamado a cada volta. Devolve o tamanho da mensagem a enviar, ou 0.
  size_t tick(uint32_t agora, uint8_t *m) {
    if (pedidoId && agora - pedidoMs > PEDIDO_MS) cortar(agora);
    if (seguir && agora - ecoMs > SEM_ECO_MS) cortar(agora);
    if (!temSessao || (int32_t)(agora - envioMs) < 0) return 0;
    envioMs = agora + (porConfirmar() || pedidoId ? URGENTE_MS : BATIMENTO_MS);
    // Sem resposta, abrandar: a insistir 4 vezes por segundo passavamos os 10 % de emissao.
    if (!ligado(agora)) envioMs = agora + BATIMENTO_MS;
    m[0] = T_BATIMENTO;
    poe32(m + 1, ++seq);
    m[5] = (uint8_t)((seguir && interruptorFechado ? F_SEGUIR : 0) | (interruptorFechado ? 0 : F_INTERRUPTOR) |
                     (pedidoId ? F_LIGAR | pedidoId << 4 : 0));
    assina(chave, m, N_BATIMENTO, sessao);
    enviadas++;
    return N_BATIMENTO;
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
    teveEco = ouviuBarco = true;
    respostas++;
    rssi = (int8_t)(sinal < -128 ? -128 : sinal > 0 ? 0 : sinal);
    fechado = m[9] & E_FECHADO;
    bancada = m[9] & E_BANCADA;
    pi = (Pi)(m[9] >> 3 & 7);
    motivo = (Motivo)m[10];
    ackId = m[11] & 15;
    ack = (Pedido)(m[11] >> 4);
    rssiBarco = (int8_t)m[12];
    nav.gps = m[9] & E_GPS;
    nav.lat = (int32_t)tira32(m + 13);
    nav.lon = (int32_t)tira32(m + 17);
    nav.rumo = (uint16_t)(m[21] | m[22] << 8);
    nav.vel = m[23];
    for (int i = 0; i < 3; i++) nav.volts[i] = m[24 + i];

    if (pedidoId && ackId == pedidoId) pedidoId = 0;          // entregue, aceite ou recusada
    if (seguir && !fechado && !pedidoId) seguir = false;      // o barco cortou: so LIGAR repoe
    return true;
  }
};

}  // namespace corte

#endif
