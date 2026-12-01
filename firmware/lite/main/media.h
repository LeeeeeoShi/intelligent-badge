#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "esp_err.h"
#include "display.h"

enum {
    MEDIA_HEADER_BYTES = 16,
    MEDIA_FRAME_BYTES = LCD_WIDTH * LCD_HEIGHT * 2,
    MEDIA_MAX_FRAMES = 18,
    MEDIA_SLOT_COUNT = 3,
};

typedef struct {
    size_t offset;
    uint8_t frames;
    uint8_t fps;
} badge_media_t;

typedef int (*badge_media_receive_t)(void *context, uint8_t *buffer, size_t size);

void badge_media_init(void);
badge_media_t badge_media_get(unsigned slot);
esp_err_t badge_media_read(badge_media_t media, unsigned frame, uint16_t *pixels);
esp_err_t badge_media_replace(unsigned slot, size_t size, badge_media_receive_t receive,
                              void *context);
