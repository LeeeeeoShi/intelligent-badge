#include "pcm_input.h"

#include <stdatomic.h>
#include <string.h>

#include "driver/i2s_std.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/stream_buffer.h"
#include "freertos/task.h"

enum { PCM_BUFFER_BYTES = 8192 };
static const char *TAG = "badge-headphones";
static i2s_chan_handle_t input;
static StreamBufferHandle_t pcm;
static atomic_uint callbacks;

static void input_task(void *ignored)
{
    (void)ignored;
    uint8_t samples[512];
    unsigned last_count = 0;
    TickType_t last_activity = 0;
    while (true) {
        size_t read = 0;
        if (i2s_channel_read(input, samples, sizeof(samples), &read, 30) != ESP_OK || !read) {
            continue;
        }
        const unsigned count = atomic_load(&callbacks);
        if (count != last_count) {
            last_count = count;
            last_activity = xTaskGetTickCount();
        }
        if (count != 0 && xTaskGetTickCount() - last_activity < pdMS_TO_TICKS(125) &&
            xStreamBufferSpacesAvailable(pcm) >= read) {
            xStreamBufferSend(pcm, samples, read, 0);
        }
    }
}

void badge_pcm_input_init(void)
{
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_SLAVE);
    const i2s_std_config_t config = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(44100),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,
                                                        I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = GPIO_NUM_27,
            .ws = GPIO_NUM_25,
            .dout = I2S_GPIO_UNUSED,
            .din = GPIO_NUM_26,
        },
    };
    pcm = xStreamBufferCreate(PCM_BUFFER_BYTES, 4);
    ESP_ERROR_CHECK(pcm ? ESP_OK : ESP_ERR_NO_MEM);
    ESP_ERROR_CHECK(i2s_new_channel(&channel, NULL, &input));
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(input, &config));
    ESP_ERROR_CHECK(i2s_channel_enable(input));
    ESP_ERROR_CHECK(xTaskCreate(input_task, "badge_pcm_rx", 3072, NULL, 6, NULL) == pdPASS
                        ? ESP_OK : ESP_ERR_NO_MEM);
    ESP_LOGI(TAG, "I2S RX on BCLK 27, WS 25, DATA 26. Target PCM 44.1 kHz, stereo.");
}

int32_t badge_pcm_input_read(uint8_t *data, int32_t size)
{
    if (data == NULL || size <= 0) {
        return 0;
    }
    atomic_fetch_add(&callbacks, 1);
    const size_t received = xStreamBufferReceive(pcm, data, size, 0);
    memset(data + received, 0, size - received);
    return size;
}
