#pragma once
#define ESP_OK 0
struct esp_task_wdt_config_t { unsigned timeout_ms, idle_core_mask; bool trigger_panic; };
inline void esp_task_wdt_add(void*) {} inline void esp_task_wdt_reset() {} inline int esp_task_wdt_reconfigure(const esp_task_wdt_config_t*) { return 0; } inline int esp_task_wdt_init(const esp_task_wdt_config_t*) { return 0; }
