// O programa das placas (radio.ino, sem uma linha mudada) a correr num PC.
// Em falsos/ esta o que falta ao PC: radio por UDP com o tempo de emissao certo,
// Wi-Fi e pagina em localhost, serie num pseudoterminal, ecra que nao mostra nada.
// uso: placa BARCO|TERRA <porta http> <pasta>    PERDAS=0.15 perde 15 % das mensagens
// Nao prova nada sobre pinos, relogio de guarda ou radio: isso so nas placas.
#include "Arduino.h"
void setup(); void loop();
#include "../../radio.ino"
std::atomic<int> pinos[40]; SerieFalsa Serial; EspFalso ESP; FsFalso LittleFS; WiFiFalso WiFi; SpiF SPI; WireF Wire;
static int PAPEL, HTTP, RADIO; static std::string PASTA; static std::atomic<int> interr{0}; static double PERDAS;
int digitalRead(int p) { if (p == P_DIO0) return radio.ha(); if (PAPEL == TERRA && p == P_INTERRUPTOR) return access((PASTA + "/interruptor").c_str(), F_OK) == 0 ? HIGH : LOW; return pinos[p]; }
uint64_t EspFalso::getEfuseMac() { return (uint64_t)(PAPEL == BARCO ? 0xE850 : 0x804F) << 32; }
uint8_t Preferences::getUChar(const char *, uint8_t) { return PAPEL; }
void SerieFalsa::begin(int) { fd = posix_openpt(O_RDWR | O_NOCTTY | O_NONBLOCK); grantpt(fd); unlockpt(fd); std::string l = PASTA + "/serie"; ::remove(l.c_str()); int e = ::open(ptsname(fd), O_RDWR | O_NOCTTY); termios t; tcgetattr(e, &t); cfmakeraw(&t); tcsetattr(e, TCSANOW, &t); if (symlink(ptsname(fd), l.c_str())) perror("symlink"); }
static sockaddr_in end_(int p) { sockaddr_in a{}; a.sin_family = AF_INET; a.sin_port = htons(p); a.sin_addr.s_addr = htonl(INADDR_LOOPBACK); return a; }
int SX1276::begin(ConfigLoRa_t) { if (fd >= 0) close(fd); fd = socket(AF_INET, SOCK_DGRAM, 0); auto a = end_((PAPEL == BARCO ? 1 : 2) + RADIO); return bind(fd, (sockaddr *)&a, sizeof a) ? -1 : 0; }
int SX1276::transmit(uint8_t *m, size_t k) { usleep(tempo(k) * 1000); if (esp_random() / 4294967296.0 >= PERDAS) { auto a = end_((PAPEL == BARCO ? 2 : 1) + RADIO); sendto(fd, m, k, 0, (sockaddr *)&a, sizeof a); } n = 0; return 0; }
void WebServer::begin() { s = socket(AF_INET, SOCK_STREAM, 0); int u = 1; setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &u, sizeof u); auto a = end_(HTTP); if (bind(s, (sockaddr *)&a, sizeof a)) perror("bind"); listen(s, 16); fcntl(s, F_SETFL, O_NONBLOCK); }
void WebServer::handleClient() { c = accept(s, nullptr, nullptr); if (c < 0) return; timeval tv{2, 0}; setsockopt(c, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv); std::string q; char b[8192]; size_t f, L = 0;
  while ((f = q.find("\r\n\r\n")) == std::string::npos) { int n = recv(c, b, sizeof b, 0); if (n <= 0) { close(c); return; } q.append(b, n); }
  std::string h = q.substr(0, f), hl = h; for (char &x : hl) x = tolower(x); size_t i = hl.find("content-length:"); if (i != std::string::npos) L = atoi(hl.c_str() + i + 15); while (q.size() < f + 4 + L) { int n = recv(c, b, sizeof b, 0); if (n <= 0) break; q.append(b, n); }
  nosso = hl.find("\r\nx-sailsafe:") != std::string::npos; a.clear(); extra.clear(); std::string met = h.substr(0, h.find(' ')), u = h.substr(met.size() + 1); u = u.substr(0, u.find(' ')); size_t k = u.find('?');
  if (k != std::string::npos) { std::string z = u.substr(k + 1) + "&"; u = u.substr(0, k); size_t p; while ((p = z.find('&')) != std::string::npos) { std::string o = z.substr(0, p); z = z.substr(p + 1); size_t e = o.find('='); if (e != std::string::npos) a[o.substr(0, e)] = String(o.substr(e + 1)); } }
  if (L) a["plain"] = String(q.substr(f + 4, L)); auto it = r.find(met + " " + u); if (it != r.end()) it->second(); else nf(); shutdown(c, SHUT_WR); close(c); }
int main(int, char **v) { PAPEL = !strcmp(v[1], "BARCO") ? BARCO : TERRA; HTTP = atoi(v[2]); RADIO = getenv("RADIO") ? atoi(getenv("RADIO")) : 47000; PASTA = LittleFS.raiz = v[3]; PERDAS = getenv("PERDAS") ? atof(getenv("PERDAS")) : 0; setup(); int antes = -1; for (;;) { loop(); int r = pinos[4]; if (PAPEL == BARCO && r != antes) { fprintf(stderr, "%u RELES %d\n", millis(), r); antes = r; } } }
