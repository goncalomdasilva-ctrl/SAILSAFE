#pragma once
#include "Arduino.h"
struct File { FILE *f = nullptr; operator bool() const { return f; } size_t print(const String &s) { return fwrite(s.data(), 1, s.size(), f); } void close() { if (f) fclose(f); f = nullptr; } };
struct FsFalso { std::string raiz; bool begin(bool) { return true; } File open(const char *p, const char *m) { return File{fopen((raiz + p).c_str(), m)}; } void remove(const char *p) { ::remove((raiz + p).c_str()); } }; extern FsFalso LittleFS;
