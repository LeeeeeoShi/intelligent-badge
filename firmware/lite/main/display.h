#pragma once
#include <stdint.h>

enum { LCD_WIDTH = 360, LCD_HEIGHT = 360, STRIP_LINES = 20 };

typedef void (*badge_draw_strip_t)(uint16_t *pixels, int top);
void badge_display_init(void);
void badge_display_draw(badge_draw_strip_t draw);
