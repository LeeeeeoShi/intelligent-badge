#include <stdint.h>

#include "driver/i2s_std.h"
#include "esp_log.h"

void app_main(void)
{
    i2s_chan_handle_t output;
    i2s_chan_config_t channel = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    const i2s_std_config_t config = {
        .clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(44100),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,
                                                        I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = GPIO_NUM_2,
            .ws = GPIO_NUM_21,
            .dout = GPIO_NUM_18,
            .din = I2S_GPIO_UNUSED,
        },
    };
    ESP_ERROR_CHECK(i2s_new_channel(&channel, &output, NULL));
    ESP_ERROR_CHECK(i2s_channel_init_std_mode(output, &config));
    ESP_ERROR_CHECK(i2s_channel_enable(output));

    int16_t pcm[256 * 2];
    unsigned position = 0;
    ESP_LOGI("badge-pro-pcm", "Quiet 441 Hz test tone alternating left and right");
    while (true) {
        for (size_t frame = 0; frame < sizeof(pcm) / sizeof(pcm[0]) / 2; frame++) {
            const unsigned phase = position % 100;
            const int ramp = phase <= 50 ? (int)phase : 100 - (int)phase;
            const int16_t sample = ramp * 16 - 400;
            const bool left = position < 44100;
            pcm[frame * 2] = left ? sample : 0;
            pcm[frame * 2 + 1] = left ? 0 : sample;
            position = (position + 1) % 88200;
        }
        size_t written;
        ESP_ERROR_CHECK(i2s_channel_write(output, pcm, sizeof(pcm), &written, 1000));
        ESP_ERROR_CHECK(written == sizeof(pcm) ? ESP_OK : ESP_FAIL);
    }
}
