#include "motion.h"

#include <math.h>
#include <stdint.h>

#include "driver/i2c_master.h"
#include "esp_log.h"

static const char *TAG = "badge-motion";
static i2c_master_dev_handle_t sensor;
static float gravity_x;
static float gravity_y = 1.0f;
static float gravity_z;

static esp_err_t write_reg(uint8_t reg, uint8_t value)
{
    uint8_t bytes[] = {reg, value};
    return i2c_master_transmit(sensor, bytes, sizeof(bytes), 10);
}

static esp_err_t read_reg(uint8_t reg, uint8_t *bytes, size_t size)
{
    return i2c_master_transmit_receive(sensor, &reg, 1, bytes, size, 10);
}

void badge_motion_init(void)
{
    const i2c_master_bus_config_t bus_config = {
        .i2c_port = I2C_NUM_0,
        .sda_io_num = GPIO_NUM_4,
        .scl_io_num = GPIO_NUM_5,
        .clk_source = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };
    i2c_master_bus_handle_t bus;
    ESP_ERROR_CHECK(i2c_new_master_bus(&bus_config, &bus));

    for (uint16_t address = 0x6a; address <= 0x6b; address++) {
        const i2c_device_config_t config = {
            .dev_addr_length = I2C_ADDR_BIT_LEN_7,
            .device_address = address,
            .scl_speed_hz = 400000,
        };
        ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &config, &sensor));
        uint8_t identity = 0;
        if (read_reg(0x0f, &identity, 1) == ESP_OK && identity == 0x6a &&
            write_reg(0x12, 0x44) == ESP_OK && write_reg(0x10, 0x40) == ESP_OK &&
            write_reg(0x11, 0x40) == ESP_OK) {
            ESP_LOGI(TAG, "LSM6DS3TR-C ready at 0x%02x", (unsigned)address);
            return;
        }
        ESP_ERROR_CHECK(i2c_master_bus_rm_device(sensor));
        sensor = NULL;
    }
    ESP_LOGW(TAG, "LSM6DS3TR-C unavailable, using fixed downward direction");
}

static float axis(const uint8_t *bytes)
{
    return (int16_t)((uint16_t)bytes[0] | (uint16_t)bytes[1] << 8);
}

void badge_motion_update(float seconds, float *down_x, float *down_y)
{
    uint8_t bytes[12];
    if (sensor && read_reg(0x22, bytes, sizeof(bytes)) == ESP_OK) {
        const float gyro_scale = 0.0001527163f;
        const float accel_scale = -0.000061f;
        const float gx = axis(bytes) * gyro_scale;
        const float gy = -axis(bytes + 2) * gyro_scale;
        const float gz = -axis(bytes + 4) * gyro_scale;
        const float ax = axis(bytes + 6) * accel_scale;
        const float ay = -axis(bytes + 8) * accel_scale;
        const float az = -axis(bytes + 10) * accel_scale;
        const float predicted_x = gravity_x + (gz * gravity_y - gy * gravity_z) * seconds;
        const float predicted_y = gravity_y + (gx * gravity_z - gz * gravity_x) * seconds;
        const float predicted_z = gravity_z + (gy * gravity_x - gx * gravity_y) * seconds;
        const float magnitude = sqrtf(ax * ax + ay * ay + az * az);
        const float blend = magnitude > 0.75f && magnitude < 1.25f ? 0.13f : 0.0f;
        gravity_x = predicted_x + blend * (ax - predicted_x);
        gravity_y = predicted_y + blend * (ay - predicted_y);
        gravity_z = predicted_z + blend * (az - predicted_z);
        const float length = sqrtf(gravity_x * gravity_x + gravity_y * gravity_y +
                                   gravity_z * gravity_z);
        if (length > 0.001f) {
            gravity_x /= length;
            gravity_y /= length;
            gravity_z /= length;
        }
    }
    *down_x = gravity_x;
    *down_y = gravity_y;
}
