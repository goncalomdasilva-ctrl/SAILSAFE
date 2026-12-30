#pragma once
#define WIFI_AP 1
struct WiFiFalso { void mode(int) {} void softAP(const char *, const char *, int, int, int) {} }; extern WiFiFalso WiFi;
