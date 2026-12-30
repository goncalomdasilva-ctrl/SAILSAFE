#pragma once
#include "Arduino.h"
#define RADIOLIB_ERR_NONE 0
struct ConfigLoRa_t { uint32_t frequency; int spreadingFactor, codingRate, power; };
struct Module { Module(int, int, int, int) {} };
struct SX1276 { int fd = -1; uint8_t b[256]; int n = 0; double tempo(int n) { return 7.2 + 1.024 * 5 * std::ceil((8 * n - 28 + 28 + 16) / 28.0) + 8.2 + 5; }
  SX1276(Module *) {} int begin(ConfigLoRa_t); int setCRC(bool) { return 0; } int startReceive() { return 0; }
  bool ha() { if (n) return true; if (fd < 0) return false; int k = recv(fd, b, 256, MSG_DONTWAIT); n = k > 0 ? k : 0; return n; }
  size_t getPacketLength() { return n; } int readData(uint8_t *m, size_t k) { memcpy(m, b, k); n = 0; return 0; } float getRSSI() { return -60; } int transmit(uint8_t *m, size_t k); };
