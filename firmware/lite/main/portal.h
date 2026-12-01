#pragma once

#include <stdbool.h>
#include <stdint.h>
#include "esp_err.h"

void badge_portal_init(void);
esp_err_t badge_portal_open(void);
void badge_portal_tick(void);
bool badge_portal_active(void);
const char *badge_portal_pin(void);
const char *badge_portal_network_id(void);
int badge_portal_time_offset(void);
