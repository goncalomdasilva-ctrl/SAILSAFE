#pragma once
#include "LittleFS.h"
enum { HTTP_GET, HTTP_POST };
struct WebServer { int s = -1; int c = -1; std::map<std::string, std::function<void()>> r; std::function<void()> nf; std::map<std::string, String> a; bool nosso = false; std::string extra;
  WebServer(int) {} void collectHeaders(const char **, int) {} void on(const char *p, int m, std::function<void()> f) { r[std::string(m ? "POST " : "GET ") + p] = f; } void onNotFound(std::function<void()> f) { nf = f; } void begin();
  bool hasHeader(const char *) { return nosso; } bool hasArg(const char *k) { return a.count(k); } String arg(const char *k) { return a.count(k) ? a[k] : String(); } void sendHeader(const char *k, const char *v) { extra += std::string(k) + ": " + v + "\r\n"; }
  void send(int e, const char *t, const std::string &b) { std::string h = "HTTP/1.1 " + std::to_string(e) + " X\r\nContent-Type: " + t + "\r\nConnection: close\r\nContent-Length: " + std::to_string(b.size()) + "\r\n" + extra + "\r\n" + b; size_t i = 0; while (i < h.size()) { ssize_t n = ::send(c, h.data() + i, h.size() - i, MSG_NOSIGNAL); if (n <= 0) break; i += n; } }
  void send_P(int e, const char *t, const char *b) { send(e, t, b); } void streamFile(File &f, const char *t) { std::string s; char b[4096]; size_t n; while ((n = fread(b, 1, 4096, f.f)) > 0) s.append(b, n); send(200, t, s); } void handleClient(); };
