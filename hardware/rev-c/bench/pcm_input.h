#pragma once

#include <stdint.h>

void badge_pcm_input_init(void);
int32_t badge_pcm_input_read(uint8_t *data, int32_t size);
