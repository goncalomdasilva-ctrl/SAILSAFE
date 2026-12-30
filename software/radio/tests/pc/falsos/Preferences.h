#pragma once
#include "Arduino.h"
struct Preferences { void begin(const char *, bool) {} uint8_t getUChar(const char *, uint8_t); void putUChar(const char *, uint8_t) {} size_t getBytes(const char *, uint8_t *k, size_t n) { for (size_t i = 0; i < n; i++) k[i] = i * 7 + 3; return n; } size_t putBytes(const char *, uint8_t *, size_t n) { return n; } uint32_t getUInt(const char *, uint32_t) { return esp_random() & 0xfff; } void putUInt(const char *, uint32_t) {} };
