#include "media.h"

#include <string.h>

#include "esp_partition.h"
#include "esp_rom_crc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "nvs.h"

enum {
    PHOTO_BANK_BYTES = 0x40000,
    CLIP_BANK_BYTES = 0x480000,
    ERASE_SECTOR_BYTES = 0x1000,
};

_Static_assert(MEDIA_FRAME_BYTES + MEDIA_HEADER_BYTES <= PHOTO_BANK_BYTES,
               "Photo bank too small");
_Static_assert(MEDIA_FRAME_BYTES * MEDIA_MAX_FRAMES + MEDIA_HEADER_BYTES <= CLIP_BANK_BYTES,
               "Clip bank too small");

static const esp_partition_t *partition;
static nvs_handle_t settings;
static SemaphoreHandle_t lock;
static badge_media_t slots[MEDIA_SLOT_COUNT];
static uint8_t banks[MEDIA_SLOT_COUNT];
static const char *const keys[] = {"photo0", "photo1", "clip"};

static size_t bank_size(unsigned slot)
{
    return slot < 2 ? PHOTO_BANK_BYTES : CLIP_BANK_BYTES;
}

static size_t bank_offset(unsigned slot, unsigned bank)
{
    const size_t start = slot < 2 ? slot * PHOTO_BANK_BYTES * 2 : PHOTO_BANK_BYTES * 4;
    return start + bank * bank_size(slot);
}

static uint32_t read_u32(const uint8_t *bytes)
{
    return (uint32_t)bytes[0] | (uint32_t)bytes[1] << 8 |
           (uint32_t)bytes[2] << 16 | (uint32_t)bytes[3] << 24;
}

static bool parse_header(const uint8_t *header, unsigned slot, badge_media_t *media)
{
    if (memcmp(header, "BDG1", 4) || header[6] || header[7]) {
        return false;
    }

    const unsigned frames = header[4];
    const unsigned fps = header[5];
    const bool valid_kind = slot < 2 ? frames == 1 && fps == 0
                                     : frames >= 2 && frames <= MEDIA_MAX_FRAMES &&
                                       fps >= 1 && fps <= 30;
    if (!valid_kind || read_u32(header + 8) != frames * MEDIA_FRAME_BYTES) {
        return false;
    }

    media->frames = frames;
    media->fps = fps;
    return true;
}

void badge_media_init(void)
{
    partition = esp_partition_find_first(ESP_PARTITION_TYPE_DATA,
                                          ESP_PARTITION_SUBTYPE_ANY, "media");
    ESP_ERROR_CHECK(partition && partition->size >= bank_offset(2, 1) + CLIP_BANK_BYTES
                        ? ESP_OK : ESP_ERR_NOT_FOUND);
    lock = xSemaphoreCreateMutex();
    ESP_ERROR_CHECK(lock ? ESP_OK : ESP_ERR_NO_MEM);
    ESP_ERROR_CHECK(nvs_open("media", NVS_READWRITE, &settings));
    for (unsigned slot = 0; slot < MEDIA_SLOT_COUNT; slot++) {
        uint8_t bank;
        uint8_t header[MEDIA_HEADER_BYTES];
        if (nvs_get_u8(settings, keys[slot], &bank) == ESP_OK && bank < 2) {
            const size_t start = bank_offset(slot, bank);
            if (esp_partition_read(partition, start, header, sizeof(header)) == ESP_OK &&
                parse_header(header, slot, &slots[slot])) {
                banks[slot] = bank;
                slots[slot].offset = start + MEDIA_HEADER_BYTES;
            }
        }
    }
}

badge_media_t badge_media_get(unsigned slot)
{
    xSemaphoreTake(lock, portMAX_DELAY);
    const badge_media_t media = slots[slot];
    xSemaphoreGive(lock);
    return media;
}

esp_err_t badge_media_read(badge_media_t media, unsigned frame, uint16_t *pixels)
{
    if (frame >= media.frames) {
        return ESP_ERR_INVALID_ARG;
    }
    xSemaphoreTake(lock, portMAX_DELAY);
    esp_err_t result = ESP_ERR_NOT_FOUND;
    for (unsigned slot = 0; slot < MEDIA_SLOT_COUNT; slot++) {
        if (slots[slot].frames && slots[slot].offset == media.offset) {
            result = frame < slots[slot].frames
                         ? esp_partition_read(partition, media.offset + frame * MEDIA_FRAME_BYTES,
                                              pixels, MEDIA_FRAME_BYTES)
                         : ESP_ERR_INVALID_ARG;
            break;
        }
    }
    xSemaphoreGive(lock);
    return result;
}

static bool receive_all(badge_media_receive_t receive, void *context, uint8_t *buffer, size_t size)
{
    while (size > 0) {
        const int count = receive(context, buffer, size);
        if (count <= 0 || (size_t)count > size) {
            return false;
        }
        buffer += count;
        size -= count;
    }
    return true;
}

// The HTTP server calls this from its one upload task. The render task reads published banks.
esp_err_t badge_media_replace(unsigned slot, size_t size, badge_media_receive_t receive,
                              void *context)
{
    if (slot >= MEDIA_SLOT_COUNT || size < MEDIA_HEADER_BYTES ||
        size > bank_size(slot)) {
        return ESP_ERR_INVALID_SIZE;
    }
    uint8_t header[MEDIA_HEADER_BYTES];
    badge_media_t media;
    if (!receive_all(receive, context, header, sizeof(header))) {
        return ESP_ERR_TIMEOUT;
    }
    if (!parse_header(header, slot, &media) ||
        size != MEDIA_HEADER_BYTES + read_u32(header + 8)) {
        return ESP_ERR_INVALID_ARG;
    }

    const uint8_t target = banks[slot] ^ 1u;
    const size_t start = bank_offset(slot, target);
    uint8_t data[ERASE_SECTOR_BYTES];
    uint32_t crc = 0;
    for (size_t written = MEDIA_HEADER_BYTES; written < size;) {
        const size_t sector = written / ERASE_SECTOR_BYTES * ERASE_SECTOR_BYTES;
        const size_t remaining = ERASE_SECTOR_BYTES - (written - sector);
        const size_t block = remaining < size - written ? remaining : size - written;
        if (!receive_all(receive, context, data, block)) {
            return ESP_ERR_TIMEOUT;
        }
        // ROM returns the uncomplemented CRC. Chain using the standard zlib convention.
        crc = ~esp_rom_crc32_le(~crc, data, block);
        esp_err_t result = esp_partition_erase_range(partition, start + sector, ERASE_SECTOR_BYTES);
        if (result == ESP_OK) {
            result = esp_partition_write(partition, start + written, data, block);
        }
        if (result != ESP_OK) {
            return result;
        }
        written += block;
    }
    if (crc != read_u32(header + 12)) {
        return ESP_ERR_INVALID_CRC;
    }
    esp_err_t result = esp_partition_write(partition, start, header, sizeof(header));
    if (result != ESP_OK) {
        return result;
    }

    xSemaphoreTake(lock, portMAX_DELAY);
    result = nvs_set_u8(settings, keys[slot], target);
    if (result == ESP_OK) {
        result = nvs_commit(settings);
    }
    if (result == ESP_OK) {
        banks[slot] = target;
        media.offset = start + MEDIA_HEADER_BYTES;
        slots[slot] = media;
    }
    xSemaphoreGive(lock);
    return result;
}
