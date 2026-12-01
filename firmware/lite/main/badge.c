#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "driver/gpio.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_random.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs_flash.h"

#include "display.h"
#include "media.h"
#include "motion.h"
#include "portal.h"

enum {
    PARTICLES = 48,
    BUTTON_PIN = GPIO_NUM_7,
    CLOCK_SCENE = MEDIA_SLOT_COUNT,
    CLOCK_SYNCED_MINIMUM = 1704067200,
};

typedef struct {
    float x, y, vx, vy;
    int trail_x, trail_y;
} particle_t;

static const char *TAG = "badge-lite";
static const uint16_t glyphs[] = {
    0x7b6f, 0x2492, 0x73e7, 0x73cf, 0x5bc9, 0x79cf,
    0x79ef, 0x7249, 0x7bef, 0x7bcf, 0x0410, 0x01c0, 0x0000,
};
static uint16_t *artwork;
static particle_t particles[PARTICLES];
static bool show_art;
static unsigned scene = CLOCK_SCENE;
static badge_media_t active_media;
static unsigned active_frame;
static int64_t clip_start;
static char clock_digits[6];

static uint16_t wire_color(uint16_t rgb565)
{
    return __builtin_bswap16(rgb565);
}

static int random_below(unsigned limit)
{
    return esp_random() % limit;
}

static void update_particles(float delta, float dx, float dy)
{
    for (unsigned i = 0; i < PARTICLES; i++) {
        particle_t *particle = &particles[i];
        const float speed = i % 2 ? 180.0f : 360.0f;
        particle->vx += (dx * speed - 2.0f * particle->vx) * delta;
        particle->vy += (dy * speed - 2.0f * particle->vy) * delta;
        particle->x += particle->vx * delta;
        particle->y += particle->vy * delta;
        if (particle->x < 0) particle->x += LCD_WIDTH;
        if (particle->x >= LCD_WIDTH) particle->x -= LCD_WIDTH;
        if (particle->y < 0) particle->y += LCD_HEIGHT;
        if (particle->y >= LCD_HEIGHT) particle->y -= LCD_HEIGHT;
        particle->trail_x = (int)(particle->x - particle->vx * 0.055f);
        particle->trail_y = (int)(particle->y - particle->vy * 0.055f);
    }
}

static void dot(uint16_t *pixels, int top, int x, int y, uint16_t color)
{
    if (x >= 0 && x < LCD_WIDTH && y >= top && y < top + STRIP_LINES) {
        pixels[(y - top) * LCD_WIDTH + x] = color;
    }
}

static void digits(uint16_t *pixels, int top, int y, int scale, const char *text, uint16_t color)
{
    const int length = strlen(text);
    const int x = (LCD_WIDTH - (4 * length - 1) * scale) / 2;
    for (int row = 0; row < STRIP_LINES; row++) {
        const int screen_y = top + row;
        if (screen_y < y || screen_y >= y + 5 * scale) {
            continue;
        }
        const int glyph_row = (screen_y - y) / scale;
        for (int i = 0; i < length; i++) {
            const char ch = text[i];
            const unsigned glyph = ch >= '0' && ch <= '9' ? ch - '0'
                                   : ch == ':' ? 10 : ch == '-' ? 11 : 12;
            const unsigned mask = glyphs[glyph] >> ((4 - glyph_row) * 3);
            for (int col = 0; col < 3; col++) {
                if (mask & (4u >> col)) {
                    for (int pixel = 0; pixel < scale; pixel++) {
                        dot(pixels, top, x + (i * 4 + col) * scale + pixel, screen_y, color);
                    }
                }
            }
        }
    }
}

static void paint(uint16_t *pixels, int top)
{
    if (badge_portal_active()) {
        memset(pixels, 0, LCD_WIDTH * STRIP_LINES * sizeof(*pixels));
        digits(pixels, top, 113, 11, badge_portal_network_id(), wire_color(0x67df));
        digits(pixels, top, 191, 7, badge_portal_pin(), wire_color(0xffff));
        return;
    }

    if (show_art) {
        memcpy(pixels, artwork + top * LCD_WIDTH, LCD_WIDTH * STRIP_LINES * sizeof(*pixels));
    } else {
        for (int row = 0; row < STRIP_LINES; row++) {
            const uint16_t shade = wire_color(0x10a9 + (top + row) / 40);
            for (int x = 0; x < LCD_WIDTH; x++) {
                pixels[row * LCD_WIDTH + x] = shade;
            }
        }
    }
    for (unsigned i = 0; i < PARTICLES; i++) {
        const int x = particles[i].x;
        const int y = particles[i].y;
        if (scene == 1 || scene == 2) {
            const uint16_t tint = wire_color(i % 2 ? 0x66ff : 0xed1f);
            const int dx = x - particles[i].trail_x;
            const int dy = y - particles[i].trail_y;
            const int steps = (abs(dx) > abs(dy) ? abs(dx) : abs(dy)) + 1;
            for (int step = 0; step < steps; step++) {
                dot(pixels, top, x - dx * step / steps, y - dy * step / steps, tint);
            }
        } else {
            const uint16_t ice = wire_color(i % 3 ? 0xc71f : 0xffff);
            dot(pixels, top, x, y, ice);
            dot(pixels, top, x + 1, y, ice);
            dot(pixels, top, x, y + 1, ice);
        }
    }
    if (scene == CLOCK_SCENE) {
        digits(pixels, top, 147, 13, clock_digits, wire_color(0xffff));
    }
}

static void update_scene(int64_t now)
{
    if (scene == CLOCK_SCENE) {
        show_art = false;
        time_t current = time(NULL);
        if (current >= CLOCK_SYNCED_MINIMUM) {
            current += badge_portal_time_offset() * 60;
            struct tm local;
            gmtime_r(&current, &local);
            strftime(clock_digits, sizeof(clock_digits), "%H:%M", &local);
        } else {
            memcpy(clock_digits, "--:--", sizeof(clock_digits));
        }
        return;
    }
    const badge_media_t media = badge_media_get(scene);
    const bool changed = !show_art || media.offset != active_media.offset ||
                         media.frames != active_media.frames;
    if (changed) {
        clip_start = now;
    }
    if (!media.frames) {
        show_art = false;
        return;
    }
    const unsigned frame = media.fps ? ((now - clip_start) * media.fps / 1000000) % media.frames : 0;
    if (changed || frame != active_frame) {
        show_art = badge_media_read(media, frame, artwork) == ESP_OK;
        active_media = media;
        active_frame = frame;
    }
}

static void next_scene(void)
{
    do {
        scene = (scene + 1) % (CLOCK_SCENE + 1);
    } while (scene != CLOCK_SCENE && !badge_media_get(scene).frames);
    show_art = false;
}

static void check_button(int64_t now)
{
    static bool sample, stable, long_fired;
    static int64_t changed, pressed;
    const bool down = gpio_get_level(BUTTON_PIN) == 0;
    if (down != sample) {
        sample = down;
        changed = now;
    }
    if (sample != stable && now - changed >= 30000) {
        stable = sample;
        if (stable) {
            pressed = now;
            long_fired = false;
        } else if (!long_fired && !badge_portal_active()) {
            next_scene();
        }
    }
    if (stable && !long_fired && now - pressed >= 2000000) {
        long_fired = true;
        const esp_err_t result = badge_portal_open();
        if (result != ESP_OK) {
            ESP_LOGW(TAG, "Upload Wi-Fi could not start: %s", esp_err_to_name(result));
        }
    }
}

void app_main(void)
{
    ESP_ERROR_CHECK(nvs_flash_init());
    badge_display_init();
    badge_motion_init();
    badge_media_init();
    badge_portal_init();
    artwork = heap_caps_malloc(MEDIA_FRAME_BYTES, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    ESP_ERROR_CHECK(artwork ? ESP_OK : ESP_ERR_NO_MEM);

    const gpio_config_t button = {
        .pin_bit_mask = 1ULL << BUTTON_PIN,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&button));
    for (unsigned i = 0; i < PARTICLES; i++) {
        particles[i].x = random_below(LCD_WIDTH);
        particles[i].y = random_below(LCD_HEIGHT);
    }

    int64_t last_frame = esp_timer_get_time();
    int64_t report_start = last_frame;
    unsigned frames = 0;
    while (true) {
        const int64_t now = esp_timer_get_time();
        check_button(now);
        badge_portal_tick();
        const bool portal = badge_portal_active();
        const int frame_period_us = portal ? 100000 : 32000;
        if (now - last_frame >= frame_period_us) {
            const float delta = fminf((now - last_frame) / 1000000.0f, 0.07f);
            last_frame = now;
            if (!portal) {
                float dx, dy;
                badge_motion_update(delta, &dx, &dy);
                update_particles(delta, dx, dy);
                update_scene(now);
                frames++;
            }
            badge_display_draw(paint);
        }
        if (now - report_start >= 3000000) {
            ESP_LOGI(TAG, "Display loop: %.1f fps (upload screen excluded)",
                     frames * 1000000.0 / (now - report_start));
            report_start = now;
            frames = 0;
        }
        vTaskDelay(1);
    }
}
