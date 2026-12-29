// Testes do corte a distancia. Correm num PC, sem placas:
//   g++ -std=c++11 -Wall -Wextra -o /tmp/tc software/radio/tests/test_corte.cpp && /tmp/tc
//
// Testam a decisao, com as duas pontas a falar por um radio a fingir. Nao
// provam que um rele abre: isso so na bancada (TEST-012 a TEST-016).

#include <cstdio>
#include <cstdlib>
#include <vector>
#include "../corte.h"

using namespace corte;

static int falhas = 0, total = 0;
#define CHECK(c, msg)                                            \
  do {                                                           \
    total++;                                                     \
    if (!(c)) {                                                  \
      printf("FALHA  %-60s (linha %d)\n", msg, __LINE__);        \
      falhas++;                                                  \
    }                                                            \
  } while (0)

static uint8_t K[16];
typedef std::vector<uint8_t> Msg;

// As duas pontas e o ar entre elas, em passos de 5 ms.
struct Mundo {
  Barco b;
  Terra t;
  uint32_t agora;
  int perdeSubida, perdeDescida;        // em 100
  bool piVivo;
  Pi pi;
  uint32_t proximoPi, sessao, abriuEm;
  std::vector<Msg> gravadas, respostas;
  uint32_t emiteDe[2], emiteAte[2];     // quem emite nao ouve: 0 = terra, 1 = barco
  struct Voo { uint32_t sai, chega; bool paraBarco; Msg m; };
  std::vector<Voo> ar;

  explicit Mundo(uint32_t inicio = 0)
      : agora(inicio), perdeSubida(0), perdeDescida(0), piVivo(true), pi(PI_DISARMED), proximoPi(inicio),
        sessao(1000), abriuEm(0) {
    emiteDe[0] = emiteDe[1] = emiteAte[0] = emiteAte[1] = inicio - 1000;
    b.begin(K, sessao, agora);
    t.begin(K, agora);
    t.interruptor(true, agora);
  }
  void emite(bool paraBarco, const uint8_t *m, size_t n) {
    Voo v = {agora, agora + (paraBarco ? 50u : 80u), paraBarco, Msg(m, m + n)};
    emiteDe[paraBarco ? 0 : 1] = v.sai;
    emiteAte[paraBarco ? 0 : 1] = v.chega;
    (paraBarco ? gravadas : respostas).push_back(v.m);
    if (rand() % 100 >= (paraBarco ? perdeSubida : perdeDescida)) ar.push_back(v);
  }
  void passo() {
    uint8_t m[N_MAX];
    const bool antes = b.fechado;
    agora += 5;
    if (piVivo && (int32_t)(agora - proximoPi) >= 0) {
      Navegacao n;
      n.limpa();
      b.piDiz(pi, n, agora);
      proximoPi = agora + 500;
    }
    for (size_t i = 0; i < ar.size();) {
      if ((int32_t)(agora - ar[i].chega) < 0) { i++; continue; }
      Voo v = ar[i];
      ar.erase(ar.begin() + i);
      const int quem = v.paraBarco ? 1 : 0;
      if ((int32_t)(emiteAte[quem] - v.sai) > 0 && (int32_t)(v.chega - emiteDe[quem]) > 0) continue;
      if (v.paraBarco) {
        if (b.recebe(v.m.data(), v.m.size(), -60, agora)) emite(false, m, b.estado(m, true, agora));
      } else {
        t.recebe(v.m.data(), v.m.size(), -61, agora);
      }
    }
    if (b.tick(agora, rand())) emite(false, m, b.estado(m, false, agora));
    if (antes && !b.fechado) abriuEm = agora;
    const size_t n = t.tick(agora, m);
    if (n) emite(true, m, n);
  }
  void corre(uint32_t ms) { for (uint32_t i = 0; i < ms; i += 5) passo(); }
  bool liga() {
    corre(6000);
    if (t.ligar(agora, t.cortes) != L_OK) return false;
    corre(1000);
    return b.fechado && t.fechado;
  }
};

static void test_siphash() {
  // vetores do artigo (Aumasson e Bernstein, 2012): chave 00..0f
  uint8_t k[16], m[16];
  for (int i = 0; i < 16; i++) k[i] = m[i] = (uint8_t)i;
  CHECK(sipHash(k, m, 15) == 0xa129ca6149be45e5ULL, "siphash, 15 bytes");
  CHECK(sipHash(k, m, 0) == 0x726fdb47dd0e0e31ULL, "siphash, vazia");
}

static void test_arranque() {
  Mundo w;
  CHECK(!w.b.fechado, "nasce aberto");
  w.corre(20000);
  CHECK(w.t.ligado(w.agora), "as duas encontram-se sozinhas");
  CHECK(!w.b.fechado, "ligacao so por si nao fecha reles");
  CHECK(!w.t.seguir, "a terra nasce em corte");
}

static void test_liga_e_corta() {
  Mundo w;
  CHECK(w.liga(), "LIGAR fecha os reles e a terra sabe");
  w.corre(60000);
  CHECK(w.b.fechado, "ficam fechados com radio bom");
  uint32_t t0 = w.agora;
  w.t.cortar(w.agora);
  w.corre(400);
  CHECK(!w.b.fechado && w.abriuEm - t0 <= 400, "CORTAR abre");
  CHECK(w.b.motivo == M_PAGINA && !w.t.fechado, "motivo certo e confirmado em terra");
  w.corre(20000);
  CHECK(!w.b.fechado, "continua aberto");
  CHECK(w.liga(), "volta a ligar com ordem nova");
  t0 = w.agora;
  w.t.interruptor(false, w.agora);
  w.corre(400);
  CHECK(!w.b.fechado && w.abriuEm - t0 <= 400 && w.b.motivo == M_INTERRUPTOR, "o interruptor corta");
  CHECK(w.t.ligar(w.agora, w.t.cortes) == L_INTERRUPTOR, "LIGAR recusado com o interruptor em corte");
  w.t.interruptor(true, w.agora);
  w.corre(20000);
  CHECK(!w.b.fechado, "repor o interruptor nao fecha nada");
}

static void test_tempo_de_corte() {
  // Em qualquer altura do segundo, mesmo com o barco a meio de uma resposta.
  uint32_t pior = 0;
  for (int atraso = 0; atraso < 1000; atraso += 5) {
    Mundo w;
    w.liga();
    w.corre(3000 + atraso);
    const uint32_t t0 = w.agora;
    w.t.cortar(w.agora);
    w.corre(1000);
    CHECK(!w.b.fechado && !w.t.fechado, "corta e confirma");
    if (w.abriuEm - t0 > pior) pior = w.abriuEm - t0;
  }
  CHECK(pior <= 400, "CORTAR abre em 0,4 s ou menos");
  printf("    corte com radio bom: %u ms no pior caso\n", (unsigned)pior);
}

static void test_ligar_atrasado() {
  Mundo w;
  w.corre(6000);
  const uint32_t visto = w.t.cortes;
  w.t.cortar(w.agora);
  CHECK(w.t.ligar(w.agora, visto) == L_ANTIGA, "um LIGAR que chega depois do CORTAR nao vale");
  w.corre(3000);
  CHECK(!w.b.fechado, "e os reles ficam abertos");
}

static void test_perda_de_radio() {
  for (int i = 0; i < 200; i++) {
    srand(i);
    Mundo w;
    CHECK(w.liga(), "liga");
    w.corre(rand() % 1000);
    const uint32_t t0 = w.agora;
    w.perdeSubida = w.perdeDescida = 100;
    w.corre(3000);
    CHECK(!w.b.fechado && w.abriuEm - t0 <= 3000 && w.b.motivo == M_SEM_RADIO, "TEST-013: abre em 3 s ou menos");
    w.perdeSubida = w.perdeDescida = 0;
    w.corre(30000);
    CHECK(w.t.ligado(w.agora) && !w.b.fechado, "TEST-015: voltar a ter radio nao fecha");
    CHECK(w.b.motivo == M_SEM_RADIO, "o motivo do corte nao se perde");
    CHECK(w.liga(), "e depois volta a ligar com ordem nova");
  }
}

static void test_so_um_sentido() {
  Mundo w;
  w.liga();
  const uint32_t t0 = w.agora;
  w.perdeDescida = 100;                 // o barco ouve, mas nao se faz ouvir
  w.corre(8000);
  CHECK(!w.b.fechado && w.abriuEm - t0 < 6000, "sem respostas, a terra manda cortar");
}

static void test_pi() {
  Mundo w;
  w.piVivo = false;
  w.corre(6000);
  w.t.ligar(w.agora, w.t.cortes);
  w.corre(1000);
  CHECK(!w.b.fechado && w.t.ack == P_PI_CALADO && !w.t.seguir, "Pi calado: recusa");
  w.piVivo = true;
  w.pi = PI_ARMED;
  w.corre(1000);
  w.t.ligar(w.agora, w.t.cortes);
  w.corre(1000);
  CHECK(!w.b.fechado && w.t.ack == P_PI_ARMADO, "Pi armado: recusa");
  w.pi = PI_DISARMED;
  w.corre(5000);
  CHECK(!w.b.fechado, "a ordem recusada nao fica guardada");
  CHECK(w.liga(), "Pi desarmado: aceita");
  w.pi = PI_NAV;
  w.corre(10000);
  CHECK(w.b.fechado, "armar depois nao corta");
  Mundo v;
  v.piVivo = false;
  v.b.bancada = true;
  CHECK(v.liga() && v.t.bancada, "bancada dispensa o Pi e a terra ve");
  Mundo a;
  a.b.avaria = true;
  a.corre(6000);
  a.t.ligar(a.agora, a.t.cortes);
  a.corre(1000);
  CHECK(!a.b.fechado && a.t.ack == P_AVARIA, "saida com defeito: recusa");
}

static void test_reinicios() {
  Mundo w;
  w.liga();
  w.b.begin(K, ++w.sessao, w.agora, true);          // o watchdog reiniciou o barco
  CHECK(!w.b.fechado, "reinicio do barco abre");
  w.corre(20000);
  CHECK(!w.b.fechado && w.t.ligado(w.agora) && w.t.motivo == M_ENCRAVOU, "TEST-014: reencontram-se em corte");
  CHECK(!w.t.seguir, "a terra percebe que tem de ligar outra vez");
  CHECK(w.liga(), "e liga");
  w.t.begin(K, w.agora);                             // reinicia a placa de terra
  w.t.interruptor(true, w.agora);
  const uint32_t t0 = w.agora;
  w.corre(3000);
  CHECK(!w.b.fechado && w.abriuEm - t0 <= 3000, "reinicio da terra corta");
  w.corre(10000);
  CHECK(w.t.ligado(w.agora) && !w.b.fechado && w.liga(), "e recupera");
}

static void test_ataques() {
  Mundo w;
  w.liga();
  std::vector<Msg> velhas = w.gravadas, ditas = w.respostas;
  w.t.cortar(w.agora);
  w.corre(1000);
  int aceites = 0;
  for (size_t i = 0; i < velhas.size(); i++) aceites += w.b.recebe(velhas[i].data(), velhas[i].size(), -30, w.agora);
  CHECK(aceites == 0 && !w.b.fechado, "mensagens gravadas nao ligam nada");
  w.b.begin(K, ++w.sessao, w.agora);
  for (size_t i = 0; i < velhas.size(); i++) aceites += w.b.recebe(velhas[i].data(), velhas[i].size(), -30, w.agora);
  CHECK(aceites == 0, "nem depois de o barco reiniciar");

  Mundo v;
  v.corre(6000);
  std::vector<Msg> abertas = v.respostas;            // gravadas com os reles abertos
  v.liga();
  for (size_t i = 0; i < abertas.size(); i++) v.t.recebe(abertas[i].data(), abertas[i].size(), -30, v.agora);
  CHECK(v.t.fechado && v.t.seguir, "resposta velha nao muda o que a pagina mostra");

  // A mesma ordem LIGAR, insistida depois de um corte, nao volta a fechar.
  Barco d;
  d.begin(K, 77, 0);
  d.bancada = true;
  const uint8_t flags[] = {F_SEGUIR | F_LIGAR | 1 << 4, 0, F_SEGUIR | F_LIGAR | 1 << 4, F_SEGUIR | F_LIGAR | 2 << 4};
  const bool fica[] = {true, false, false, true};
  for (int i = 0; i < 4; i++) {
    uint8_t x[N_MAX] = {T_BATIMENTO};
    poe32(x + 1, i + 1);
    x[5] = flags[i];
    assina(K, x, N_BATIMENTO, 77);
    CHECK(d.recebe(x, N_BATIMENTO, -30, 100 * i) && d.fechado == fica[i], "cada ordem LIGAR vale uma vez");
  }

  Msg m = v.gravadas.back();
  Barco copia = v.b;
  copia.seq = 0;
  CHECK(copia.recebe(m.data(), m.size(), -30, v.agora), "a original passa");
  for (size_t byte = 0; byte < m.size(); byte++)
    for (int bit = 0; bit < 8; bit++) {
      Msg x = m;
      x[byte] ^= (uint8_t)(1 << bit);
      copia = v.b;
      copia.seq = 0;
      CHECK(!copia.recebe(x.data(), x.size(), -30, v.agora), "um bit trocado: recusada");
    }
  uint8_t outra[16] = {9};
  Terra intruso = v.t;
  memcpy(intruso.chave, outra, 16);
  intruso.envioMs = v.agora;
  uint8_t b[N_MAX];
  size_t n = intruso.tick(v.agora, b);
  CHECK(n && !v.b.recebe(b, n, -30, v.agora), "outra chave: recusada");
  for (int i = 0; i < 20000; i++) {
    uint8_t lixo[N_MAX];
    for (size_t j = 0; j < N_MAX; j++) lixo[j] = (uint8_t)rand();
    lixo[0] = i & 1 ? T_BATIMENTO : T_ESTADO;
    if (v.b.recebe(lixo, i & 2 ? N_BATIMENTO : rand() % N_MAX, -30, v.agora) ||
        v.t.recebe(lixo, i & 2 ? N_ESTADO : rand() % N_MAX, -30, v.agora)) { CHECK(false, "lixo aceite"); break; }
  }
}

static void test_radio_mau() {
  // Com um terco das mensagens perdidas em cada sentido, durante muito tempo:
  // nunca fechado sem ordem, nunca fechado mais de 2,8 s sem uma mensagem valida.
  for (int s = 0; s < 60; s++) {
    srand(1000 + s);
    Mundo w((uint32_t)-30000);                      // o relogio da a volta a meio
    w.perdeSubida = w.perdeDescida = 33;
    bool pediu = false, antes = false;
    uint32_t ordens = 0, fechos = 0;
    for (int i = 0; i < 60000; i++) {
      if (rand() % 3000 == 0) { pediu = w.t.ligar(w.agora, w.t.cortes) == L_OK; ordens += pediu; }
      if (rand() % 5000 == 0) w.t.cortar(w.agora);
      w.passo();
      if (w.b.fechado && !antes) fechos++;
      antes = w.b.fechado;
      if (w.b.fechado && w.agora - w.b.ultimaMs > SEM_RADIO_MS) { CHECK(false, "fechado sem radio"); break; }
      if (fechos > ordens) { CHECK(false, "fechou sem ordem"); break; }
    }
    CHECK(ordens > 0 && fechos > 0, "o ensaio chegou a ligar");
  }
}

static void test_tempo_de_emissao() {
  // SF7, 125 kHz, 4/5: 46,3 ms por batimento e 77,1 ms por estado
  Mundo w;
  w.liga();
  w.gravadas.clear();
  w.respostas.clear();
  w.corre(600000);
  CHECK(w.gravadas.size() * 46.3 / 600000 < 0.10, "terra abaixo de 10 %");
  CHECK(w.respostas.size() * 77.1 / 600000 < 0.10, "barco abaixo de 10 %");
  printf("    emissao: terra %.1f %%, barco %.1f %%\n", w.gravadas.size() * 4630.0 / 600000, w.respostas.size() * 7710.0 / 600000);
  w.t.cortar(w.agora);
  w.perdeSubida = 100;                              // corte que nao chega: insistir sem abusar
  w.gravadas.clear();
  w.corre(600000);
  CHECK(w.gravadas.size() * 46.3 / 600000 < 0.10, "terra abaixo de 10 % mesmo a insistir");
}

int main() {
  for (int i = 0; i < 16; i++) K[i] = (uint8_t)(i * 7 + 3);
  test_siphash();
  test_arranque();
  test_liga_e_corta();
  test_tempo_de_corte();
  test_ligar_atrasado();
  test_perda_de_radio();
  test_so_um_sentido();
  test_pi();
  test_reinicios();
  test_ataques();
  test_radio_mau();
  test_tempo_de_emissao();
  printf("%d verificacoes, %d falhas\n", total, falhas);
  return falhas ? 1 : 0;
}
