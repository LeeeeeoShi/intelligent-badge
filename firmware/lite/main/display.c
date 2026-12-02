#include "display.h"
#include <stdint.h>

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_heap_caps.h"
#include "esp_lcd_gc9b72.h"
#include "esp_lcd_io_spi.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

enum {
    LCD_CLOCK_HZ = 32000000,
    GPIO_CS = 10,
    GPIO_CLOCK = 12,
    GPIO_DATA0 = 11,
    GPIO_DATA1 = 13,
    GPIO_DATA2 = 14,
    GPIO_DATA3 = 15,
    GPIO_RESET = 16,
    GPIO_BACKLIGHT = 18,
};

static const char *TAG = "badge-display";
static SemaphoreHandle_t completed;
static uint16_t *strips[2];
static esp_lcd_panel_handle_t panel;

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

static void wait_for_transfer(SemaphoreHandle_t completed)
{
    ESP_ERROR_CHECK(xSemaphoreTake(completed, pdMS_TO_TICKS(1000)) == pdTRUE
                        ? ESP_OK : ESP_ERR_TIMEOUT);
}

void badge_display_init(void)
{
#ifdef CONFIG_BADGE_P0_BACKLIGHT
    ESP_ERROR_CHECK(gpio_set_level(GPIO_BACKLIGHT, 0));
    ESP_ERROR_CHECK(gpio_set_direction(GPIO_BACKLIGHT, GPIO_MODE_OUTPUT));
#endif
    completed = xSemaphoreCreateBinary();
    ESP_ERROR_CHECK(completed ? ESP_OK : ESP_ERR_NO_MEM);
    for (int index = 0; index < 2; index++) {
        strips[index] = heap_caps_malloc(LCD_WIDTH * STRIP_LINES * sizeof(uint16_t),
                                         MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL);
        ESP_ERROR_CHECK(strips[index] ? ESP_OK : ESP_ERR_NO_MEM);
    }
    panel = initialize_panel(completed);
#ifdef CONFIG_BADGE_P0_BACKLIGHT
    ESP_ERROR_CHECK(gpio_set_level(GPIO_BACKLIGHT, 1));
#endif
    ESP_LOGI(TAG, "GC9B72 requested write clock: %d Hz", LCD_CLOCK_HZ);
}

void badge_display_draw(badge_draw_strip_t draw)
{
    for (int y = 0; y < LCD_HEIGHT; y += STRIP_LINES) {
        uint16_t *strip = strips[(y / STRIP_LINES) % 2];
        draw(strip, y);
        if (y != 0) {
            wait_for_transfer(completed);
        }
        ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel, 0, y, LCD_WIDTH,
                                                  y + STRIP_LINES, strip));
    }
    wait_for_transfer(completed);
}
