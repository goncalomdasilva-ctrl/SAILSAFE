// Testes do corte a distancia. Correm num PC, sem placas:
//   g++ -std=c++11 -Wall -Wextra -o /tmp/tc software/radio/tests/test_corte.cpp && /tmp/tc
//
// Testam a decisao, com as duas pontas a falar por um radio a fingir. Nao
// provam que um rele abre: isso so na bancada (TEST-012 a TEST-016).

#include <cstdio>
#include <cstdlib>
#include <string>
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

// Tempo no ar em SF7, 125 kHz, 4/5, com 8 simbolos de preambulo e CRC, em ms.
static double noAr(size_t bytes) {
  const int grupos = (int)((8 * bytes + 16 + 27) / 28);
  return (12.25 + 8 + 5 * grupos) * 1.024;
}
typedef std::vector<uint8_t> Msg;

// As duas pontas e o ar entre elas, em passos de 5 ms.
struct Mundo {
  Barco b;
  Terra t;
  uint32_t agora;
  int perdeSubida, perdeDescida;        // em 100
  bool piVivo;
  Pi pi;
  Navegacao nav;
  uint32_t proximoPi, sessao, abriuEm;
  std::vector<Msg> gravadas, respostas;
  uint32_t emiteDe[2], emiteAte[2];     // quem emite nao ouve: 0 = terra, 1 = barco
  struct Voo { uint32_t sai, chega; bool paraBarco; Msg m; };
  std::vector<Voo> ar;

  explicit Mundo(uint32_t inicio = 0)
      : agora(inicio), perdeSubida(0), perdeDescida(0), piVivo(true), pi(PI_DISARMED), proximoPi(inicio),
        sessao(1000), abriuEm(0) {
    emiteDe[0] = emiteDe[1] = emiteAte[0] = emiteAte[1] = inicio - 1000;
    nav.limpa();
    b.begin(K, sessao, agora);
    t.begin(K, agora);
    t.interruptor(true, agora);
  }
  void emite(bool paraBarco, const uint8_t *m, size_t n) {
    Voo v = {agora, agora + (uint32_t)noAr(n) + 3, paraBarco, Msg(m, m + n)};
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
      b.piDiz(pi, nav, agora);
      proximoPi = agora + 500;
    }
    for (size_t i = 0; i < ar.size();) {
      if ((int32_t)(agora - ar[i].chega) < 0) { i++; continue; }
      Voo v = ar[i];
      ar.erase(ar.begin() + i);
      const int quem = v.paraBarco ? 1 : 0;
      if ((int32_t)(emiteAte[quem] - v.sai) > 0 && (int32_t)(v.chega - emiteDe[quem]) > 0) continue;
      if (v.paraBarco) {
        if (b.recebe(v.m.data(), v.m.size(), -60, agora) && b.responde) emite(false, m, b.estado(m, true, agora));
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
    if (v.b.recebe(lixo, i & 2 ? (i & 4 ? N_PONTO : N_ORDEM) : rand() % N_MAX, -30, v.agora) ||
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

// Quantas vezes por hora o barco corta sozinho com o radio a perder mensagens. A
// 30-12, com um batimento por segundo, bastavam duas seguidas: 15 % de perdas davam
// um corte a cada 45 s, e na mesa nunca se via, porque ali nao se perde nada.
static double cortesPorHora(int perdas, int horas) {
  Mundo w;
  w.liga();
  w.perdeSubida = w.perdeDescida = perdas;
  int cortes = 0;
  for (int i = 0; i < horas * 720000; i++) {
    w.passo();
    if (w.b.fechado) continue;
    cortes++;
    w.perdeSubida = w.perdeDescida = 0;
    if (!w.liga()) return 1e9;
    w.perdeSubida = w.perdeDescida = perdas;
  }
  return (double)cortes / horas;
}
static void test_aguenta_perdas() {
  srand(7);
  const double a = cortesPorHora(5, 10), b = cortesPorHora(15, 10), c = cortesPorHora(30, 4);
  printf("    cortes por hora sem ninguem mandar: %.1f com 5 %% de perdas, %.1f com 15 %%, %.0f com 30 %%\n", a, b, c);
  CHECK(a < 0.5 && b < 10, "uma mensagem perdida de vez em quando nao para o barco");
}

static double somaNoAr(const std::vector<Msg> &v) {
  double s = 0;
  for (size_t i = 0; i < v.size(); i++) s += noAr(v[i].size());
  return s;
}

static Rota rotaDe(int n, int32_t onde = 0) {
  Rota r;
  r.limpa();
  r.n = (uint8_t)n;
  for (int i = 0; i < n; i++) {
    r.lat[i] = 387360000 + onde + i * 1000;
    r.lon[i] = -91400000 - i * 900;
  }
  r.id = r.conta();
  return r;
}

static void test_le_rota() {
  Rota r;
  CHECK(leRota("1;387360000,-91400000;-1,2", r) && r.n == 2 && r.fim == FIM_FICA && r.lat[0] == 387360000 &&
            r.lon[0] == -91400000 && r.lat[1] == -1 && r.lon[1] == 2 && r.id == r.conta(), "rota bem escrita");
  // O mesmo numero tem de sair do Python: tests/test_mission.py
  CHECK(leRota("0;387360000,-91400000;387369000,-91388000", r) && r.id == 55742, "nome da rota, igual ao do Python");
  const uint16_t antes = r.id;
  const char *mas[] = {"", "0", "2;1,1", "0;", "0;1", "0;1,", "0;1,2x", "0;1,2;", "0;900000001,0", "0;0,1800000001",
                       "0;99999999999999999999,0", "x;1,2", "0 1,2", "-1;1,2"};
  for (size_t i = 0; i < sizeof mas / sizeof *mas; i++) CHECK(!leRota(mas[i], r) && r.id == antes, mas[i]);
  std::string s = "0";
  for (int i = 0; i < MAX_PONTOS; i++) s += ";1,2";
  CHECK(leRota(s.c_str(), r) && r.n == MAX_PONTOS, "30 pontos cabem");
  s += ";1,2";
  CHECK(!leRota(s.c_str(), r), "31 nao");
}

static void test_rota() {
  for (int perda = 0; perda <= 40; perda += 20)
    for (int n = 1; n <= MAX_PONTOS; n += n == 1 ? 6 : 23) {
      srand(n + perda);
      Mundo w;
      w.corre(8000);
      w.perdeSubida = w.perdeDescida = perda;
      const Rota r = rotaDe(n);
      CHECK(w.t.poeRota(r, w.agora) == L_OK, "aceita a rota");
      const uint32_t t0 = w.agora;
      while (!w.b.rota.id && w.agora - t0 < 240000) w.corre(100);
      CHECK(w.b.rota.id == r.id && !memcmp(&w.b.rota, &r, sizeof r), "chega inteira e igual");
      if (!perda && n == MAX_PONTOS) {
        printf("    30 pontos em %.0f s\n", (w.agora - t0) / 1000.0);
        CHECK(w.agora - t0 < 20000, "30 pontos em menos de 20 s");
      }
      CHECK(w.b.rotaPorEntregar(), "falta o Pi ficar com ela");
      w.nav.rota = r.id;
      w.perdeSubida = w.perdeDescida = 0;
      w.corre(4000);
      CHECK(!w.b.rotaPorEntregar() && w.t.nav.rota == r.id && !w.t.rotaPorEnviar(), "e a terra sabe que o Pi a tem");
      CHECK(!w.b.fechado, "receber uma rota nao liga nada");
    }
  Mundo w;
  w.corre(6000);
  w.t.poeRota(rotaDe(10), w.agora);
  w.corre(1500);                                     // a meio, muda de ideias
  const Rota outra = rotaDe(4, 5000);
  w.t.poeRota(outra, w.agora);
  w.corre(6000);
  CHECK(w.b.rota.id == outra.id && w.b.rota.n == 4, "fica a ultima rota, sem restos da outra");
  w.nav.rota = outra.id;
  w.b.begin(K, ++w.sessao, w.agora);                 // a placa do barco reiniciou
  w.corre(20000);
  CHECK(w.b.rota.id == outra.id, "a rota volta a subir sozinha");
  w.pi = PI_NAV;
  w.corre(3000);
  CHECK(w.t.poeRota(rotaDe(3), w.agora) == L_A_NAVEGAR && w.t.rota.id == outra.id, "a navegar nao se troca a rota");
}

static void test_ordens() {
  Mundo w;
  w.corre(6000);
  CHECK(w.t.ordem(O_COMECAR, w.agora, w.t.cortes) == L_SEM_ROTA, "sem rota nao ha COMECAR");
  const Rota r = rotaDe(3);
  w.t.poeRota(r, w.agora);
  w.corre(5000);
  CHECK(w.t.ordem(O_COMECAR, w.agora, w.t.cortes) == L_SEM_ROTA, "nem com a rota por confirmar pelo Pi");
  w.nav.rota = r.id;
  w.corre(3000);
  CHECK(w.t.ordem(O_COMECAR, w.agora, w.t.cortes) == L_OK, "com ela confirmada, sim");
  w.corre(600);
  CHECK(w.b.ordemPorEntregar(w.agora) && w.b.ordemTipo == O_COMECAR && w.b.ordemRota == r.id, "a ordem chega ao barco");
  CHECK(!w.t.ordemId && w.t.vista == w.b.ordemId && w.t.ordemR == R_ESPERA, "a terra sabe que chegou e espera pelo Pi");
  w.nav.ordem = w.b.senhaOrdem();
  w.nav.resposta = R_SEM_RUMO;
  w.corre(2500);
  CHECK(!w.b.ordemPorEntregar(w.agora) && w.t.ordemR == R_SEM_RUMO, "a resposta do Pi chega a terra");
  w.corre(20000);
  CHECK(!w.b.ordemPorEntregar(w.agora), "uma ordem so se entrega uma vez");

  // Pi que nao responde: a ordem morre e a terra fica a saber.
  CHECK(w.t.ordem(O_PARAR, w.agora, w.t.cortes) == L_OK, "outra ordem");
  w.corre(5500);
  CHECK(!w.b.ordemPorEntregar(w.agora) && w.t.ordemR == R_SEM_PI, "sem resposta do Pi, caduca");

  // CORTAR leva a frente a ordem, onde quer que ela va.
  for (int espera = 0; espera < 700; espera += 35) {
    Mundo v;
    v.liga();
    v.t.poeRota(r, v.agora);
    v.nav.rota = r.id;
    v.corre(4000);
    CHECK(v.t.ordem(O_COMECAR, v.agora, v.t.cortes) == L_OK, "ordem dada");
    v.corre(espera);
    const uint32_t visto = v.t.cortes;
    v.t.cortar(v.agora);
    v.corre(500);
    CHECK(!v.b.fechado && !v.b.ordemPorEntregar(v.agora) && !v.t.ordemId, "CORTAR anula a ordem por entregar");
    CHECK(v.t.ordem(O_COMECAR, v.agora, visto) == L_ANTIGA, "um COMECAR atrasado nao vale");
  }

  // Sem radio, a ordem nao fica guardada para mais tarde.
  Mundo p;
  p.corre(6000);
  p.t.poeRota(r, p.agora);
  p.nav.rota = r.id;
  p.corre(4000);
  p.perdeSubida = 100;
  CHECK(p.t.ordem(O_COMECAR, p.agora, p.t.cortes) == L_OK, "ordem dada sem radio");
  p.corre(4000);
  p.perdeSubida = 0;
  p.corre(15000);
  CHECK(!p.b.ordemId, "nao aparece no barco quando o radio volta");

  // Dois arranques da placa do barco dao numeros diferentes a primeira ordem.
  Barco a, c;
  a.begin(K, 5 << 16 | 7, 0);
  c.begin(K, 6 << 16 | 7, 0);
  a.ordemId = c.ordemId = 1;
  CHECK(a.senhaOrdem() != c.senhaOrdem(), "o Pi distingue a ordem 1 de hoje da de ontem");
}

static void test_corte_com_rota() {
  uint32_t pior = 0;
  for (int atraso = 0; atraso < 1200; atraso += 5) {
    Mundo w;
    w.liga();
    w.corre(3000);
    w.t.poeRota(rotaDe(30), w.agora);
    w.corre(1000 + atraso);
    CHECK(w.t.rotaPorEnviar(), "ainda a subir");
    const uint32_t t0 = w.agora;
    w.t.cortar(w.agora);
    w.corre(1000);
    CHECK(!w.b.fechado && !w.t.fechado, "corta com a rota a subir");
    if (w.abriuEm - t0 > pior) pior = w.abriuEm - t0;
  }
  CHECK(pior <= 500, "e em meio segundo ou menos");
  printf("    corte com a rota a subir: %u ms no pior caso\n", (unsigned)pior);
}

static void test_casa_e_missao() {
  Mundo w;
  w.nav.gps = true;
  w.nav.lat = 387360000;
  w.nav.lon = -91400000;
  w.nav.passo = 59;
  w.nav.chegou = true;
  w.corre(15000);
  CHECK(w.t.nav.gps && w.t.nav.lat == 387360000 && w.t.nav.lon == -91400000 && !w.t.nav.casa, "posicao sem casa");
  CHECK(w.t.nav.passo == 59 && w.t.nav.chegou && !w.t.nav.sim, "passo da rota");
  w.nav.casa = true;
  w.nav.casaLat = 111;
  w.nav.casaLon = -222;
  w.nav.sim = true;
  w.nav.chegou = false;
  bool certa = true;
  for (int i = 0; i < 300; i++) {
    w.corre(100);
    certa = certa && w.t.nav.lat == 387360000 && w.t.nav.gps;
  }
  CHECK(certa, "a casa nunca aparece no lugar da posicao");
  CHECK(w.t.nav.casa && w.t.nav.casaLat == 111 && w.t.nav.casaLon == -222 && w.t.nav.sim && !w.t.nav.chegou, "a casa chega");
  w.nav.gps = false;
  w.corre(2500);
  CHECK(!w.t.nav.gps && w.t.nav.casa, "sem GPS, a casa fica");
  w.nav.casa = false;                                // o main.py reiniciou
  w.corre(12000);
  CHECK(!w.t.nav.casa, "e sai quando o Pi deixa de a ter");
}

static void test_tempo_de_emissao() {
  CHECK(noAr(N_BATIMENTO) > 46.2 && noAr(N_BATIMENTO) < 46.5, "conta do tempo no ar");
  Mundo w;
  w.liga();
  w.gravadas.clear();
  w.respostas.clear();
  w.corre(600000);
  CHECK(somaNoAr(w.gravadas) / 600000 < 0.10, "terra abaixo de 10 %");
  CHECK(somaNoAr(w.respostas) / 600000 < 0.10, "barco abaixo de 10 %");
  printf("    emissao: terra %.1f %%, barco %.1f %%\n", somaNoAr(w.gravadas) / 6000, somaNoAr(w.respostas) / 6000);
  w.t.cortar(w.agora);
  w.perdeSubida = 100;                              // corte que nao chega: insistir sem abusar
  w.gravadas.clear();
  w.corre(600000);
  CHECK(somaNoAr(w.gravadas) / 600000 < 0.10, "terra abaixo de 10 % mesmo a insistir");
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
  test_aguenta_perdas();
  test_le_rota();
  test_rota();
  test_ordens();
  test_corte_com_rota();
  test_casa_e_missao();
  test_tempo_de_emissao();
  printf("%d verificacoes, %d falhas\n", total, falhas);
  return falhas ? 1 : 0;
}
