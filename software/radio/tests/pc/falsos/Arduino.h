#pragma once
#include <arpa/inet.h>
#include <atomic>
#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <fstream>
#include <functional>
#include <map>
#include <mutex>
#include <netinet/in.h>
#include <poll.h>
#include <random>
#include <string>
#include <sys/socket.h>
#include <termios.h>
#include <thread>
#include <time.h>
#include <unistd.h>
#include <vector>
#define F(x) x
enum { LOW = 0, HIGH = 1, INPUT, OUTPUT, INPUT_PULLUP, INPUT_PULLDOWN };
inline uint32_t millis() { static timespec z = [] { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t; }(); timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (t.tv_sec - z.tv_sec) * 1000 + (t.tv_nsec - z.tv_nsec) / 1000000; }
inline void delay(int ms) { usleep(ms * 1000); }
template <class T, class A, class B> T constrain(T x, A a, B b) { return x < (T)a ? (T)a : x > (T)b ? (T)b : x; }
inline uint32_t esp_random() { static thread_local std::mt19937 g{std::random_device{}()}; return g(); }
struct String : std::string {
  using std::string::string; String() {} String(const std::string &s) : std::string(s) {}
  String &operator+=(char c) { push_back(c); return *this; }
  String &operator+=(const char *c) { append(c); return *this; }
  String &operator+=(int v) { append(std::to_string(v)); return *this; }
  String &operator+=(unsigned v) { append(std::to_string(v)); return *this; }
  String &operator+=(uint8_t v) { append(std::to_string(v)); return *this; }
  String &operator+=(long v) { append(std::to_string(v)); return *this; }
  bool startsWith(const char *p) const { return rfind(p, 0) == 0; }
  int toInt() const { return atoi(c_str()); }
};
extern std::atomic<int> pinos[40]; int digitalRead(int p); inline void digitalWrite(int p, int v) { pinos[p] = v; } inline void pinMode(int, int) {}
struct SerieFalsa { int fd = -1; std::mutex m; void begin(int); void setRxBufferSize(int) {} void flush() {}
  int available() { pollfd p{fd, POLLIN, 0}; return poll(&p, 1, 0) > 0 && (p.revents & POLLIN); }
  int read() { uint8_t c; return ::read(fd, &c, 1) == 1 ? c : -1; }
  void poe(const std::string &s) { size_t i = 0; while (i < s.size()) { ssize_t n = write(fd, s.data() + i, s.size() - i); if (n > 0) i += n; else if (errno != EAGAIN) return; else return; } }
  void printf(const char *f, ...) __attribute__((format(printf, 2, 3))) { char t[2000]; va_list a; va_start(a, f); int n = vsnprintf(t, sizeof t, f, a); va_end(a); std::string s(t, n), o; for (char c : s) { if (c == '\n') o += "\r\n"; else o += c; } poe(o); }
  void println(const char *s = "") { poe(std::string(s) + "\r\n"); } };
extern SerieFalsa Serial;
typedef std::timed_mutex *SemaphoreHandle_t;
#define portMAX_DELAY 0
#define pdMS_TO_TICKS(x) (x)
inline SemaphoreHandle_t xSemaphoreCreateMutex() { return new std::timed_mutex; } inline void xSemaphoreTake(SemaphoreHandle_t s, int) { s->lock(); } inline void xSemaphoreGive(SemaphoreHandle_t s) { s->unlock(); }
inline void vTaskDelay(int ms) { usleep(ms * 1000); }
inline void xTaskCreatePinnedToCore(void (*f)(void *), const char *, int, void *a, int, void *, int) { std::thread(f, a).detach(); }
enum esp_reset_reason_t { ESP_RST_POWERON = 1, ESP_RST_TASK_WDT, ESP_RST_INT_WDT, ESP_RST_WDT, ESP_RST_PANIC }; inline esp_reset_reason_t esp_reset_reason() { return ESP_RST_POWERON; }
struct EspFalso { uint64_t getEfuseMac(); void restart() { _exit(3); } }; extern EspFalso ESP;
