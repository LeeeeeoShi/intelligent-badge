#include <inttypes.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_heap_caps.h"
#include "esp_lcd_gc9b72.h"
#include "esp_lcd_io_spi.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

enum {
    LCD_WIDTH = 360,
    LCD_HEIGHT = 360,
    STRIP_LINES = 20,
    LCD_CLOCK_HZ = 20000000,
    GPIO_CS = 10,
    GPIO_CLOCK = 12,
    GPIO_DATA0 = 11,
    GPIO_DATA1 = 13,
    GPIO_DATA2 = 14,
    GPIO_DATA3 = 15,
    GPIO_RESET = 16,
};

static const char *TAG = "badge-display";

static bool transfer_complete(esp_lcd_panel_io_handle_t io,
                              esp_lcd_panel_io_event_data_t *event,
                              void *context)
{
    (void)io;
    (void)event;
    BaseType_t wake = pdFALSE;
    xSemaphoreGiveFromISR((SemaphoreHandle_t)context, &wake);
    return wake == pdTRUE;
}

static esp_lcd_panel_handle_t initialize_panel(SemaphoreHandle_t completed)
{
    const spi_bus_config_t bus = GC9B72_PANEL_BUS_QSPI_CONFIG(
        GPIO_CLOCK, GPIO_DATA0, GPIO_DATA1, GPIO_DATA2, GPIO_DATA3,
        LCD_WIDTH * STRIP_LINES * sizeof(uint16_t));
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO));

    esp_lcd_panel_io_spi_config_t panel_io = GC9B72_PANEL_IO_QSPI_CONFIG(
        GPIO_CS, transfer_complete, completed);
    panel_io.pclk_hz = LCD_CLOCK_HZ;
    panel_io.trans_queue_depth = 1;
    esp_lcd_panel_io_handle_t io;
    ESP_ERROR_CHECK(esp_lcd_new_panel_io_spi((esp_lcd_spi_bus_handle_t)SPI2_HOST,
                                           &panel_io, &io));

    static const gc9b72_vendor_config_t vendor = {.flags.use_qspi_interface = 1};
    const esp_lcd_panel_dev_config_t config = {
        .reset_gpio_num = GPIO_RESET,
        .rgb_ele_order = LCD_RGB_ELEMENT_ORDER_RGB,
        .data_endian = LCD_RGB_DATA_ENDIAN_BIG,
        .bits_per_pixel = 16,
        .vendor_config = (void *)&vendor,
    };
    esp_lcd_panel_handle_t panel;
    ESP_ERROR_CHECK(esp_lcd_new_panel_gc9b72(io, &config, &panel));
    ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
    ESP_ERROR_CHECK(esp_lcd_panel_disp_on_off(panel, true));
    return panel;
}

static void draw_strip(uint16_t *pixels, int top, uint32_t frame)
{
    for (int row = 0; row < STRIP_LINES; row++) {
        const int y = top + row;
        for (int x = 0; x < LCD_WIDTH; x++) {
            uint16_t rgb565 = ((x + (int)(frame % 360)) % 360 < 180) ? 0xfbe0 : 0x071f;
            if (y >= 44 && y < 64 && x >= 100 && x < 260) {
                const unsigned bit = (x - 100) / 16;
                rgb565 = (frame & (1u << bit)) ? 0xffff : 0;
            }
            pixels[row * LCD_WIDTH + x] = __builtin_bswap16(rgb565);
        }
    }
}

static void wait_for_transfer(SemaphoreHandle_t completed)
{
    ESP_ERROR_CHECK(xSemaphoreTake(completed, pdMS_TO_TICKS(1000)) == pdTRUE
                        ? ESP_OK : ESP_ERR_TIMEOUT);
}

void app_main(void)
{
    SemaphoreHandle_t completed = xSemaphoreCreateBinary();
    ESP_ERROR_CHECK(completed ? ESP_OK : ESP_ERR_NO_MEM);
    uint16_t *strips[2];
    for (int index = 0; index < 2; index++) {
        strips[index] = heap_caps_malloc(LCD_WIDTH * STRIP_LINES * sizeof(uint16_t),
                                         MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL);
        ESP_ERROR_CHECK(strips[index] ? ESP_OK : ESP_ERR_NO_MEM);
    }
    esp_lcd_panel_handle_t panel = initialize_panel(completed);
    ESP_LOGI(TAG, "GC9B72 write clock: %d Hz", LCD_CLOCK_HZ);

    uint32_t frames = 0;
    uint32_t reported_frames = 0;
    int64_t epoch = esp_timer_get_time();
    while (true) {
        for (int y = 0; y < LCD_HEIGHT; y += STRIP_LINES) {
            uint16_t *strip = strips[(y / STRIP_LINES) % 2];
            draw_strip(strip, y, frames);
            if (y != 0) {
                wait_for_transfer(completed);
            }
            ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel, 0, y, LCD_WIDTH,
                                                       y + STRIP_LINES, strip));
        }
        wait_for_transfer(completed);
        frames++;
        const int64_t now = esp_timer_get_time();
        if (now - epoch >= 2000000) {
            const double fps = (frames - reported_frames) * 1000000.0 / (now - epoch);
            ESP_LOGI(TAG, "%" PRIu32 " frames complete, %.2f fps", frames, fps);
            epoch = now;
            reported_frames = frames;
        }
        vTaskDelay(1);
    }
}
