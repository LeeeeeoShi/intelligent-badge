#include <avr/io.h>
#include <stdint.h>
#include <util/delay.h>

enum { PIXELS = 8, CHANNELS = 3, BYTES_PER_COLOR = 3, MAX_LEVEL = 48 };

static uint8_t frame[PIXELS * CHANNELS * BYTES_PER_COLOR];

static uint8_t limited(uint8_t level)
{
    return (uint16_t)level * MAX_LEVEL / 255;
}

static uint8_t *encode_byte(uint8_t *out, uint8_t value)
{
    uint32_t encoded = 0;
    for (uint8_t mask = 0x80; mask != 0; mask >>= 1) {
        encoded <<= 3;
        encoded |= (value & mask) ? 0x06 : 0x04;
    }
    *out++ = (uint8_t)(encoded >> 16);
    *out++ = (uint8_t)(encoded >> 8);
    *out++ = (uint8_t)encoded;
    return out;
}

static void prepare_frame(uint8_t phase)
{
    uint8_t *out = frame;
    for (uint8_t pixel = 0; pixel < PIXELS; ++pixel) {
        const uint8_t hue = phase + pixel * (256 / PIXELS);
        const uint8_t offset = hue < 85 ? hue : hue < 170 ? hue - 85 : hue - 170;
        const uint8_t rising = offset * 3;
        const uint8_t falling = 255 - rising;
        const uint8_t red = hue < 85 ? falling : hue < 170 ? 0 : rising;
        const uint8_t green = hue < 85 ? rising : hue < 170 ? falling : 0;
        const uint8_t blue = hue < 85 ? 0 : hue < 170 ? rising : falling;
        out = encode_byte(out, limited(green));
        out = encode_byte(out, limited(red));
        out = encode_byte(out, limited(blue));
    }
}

static void show_frame(void)
{
    SPI0.INTFLAGS = SPI_TXCIF_bm;
    for (uint8_t i = 0; i < sizeof(frame); ++i) {
        while (!(SPI0.INTFLAGS & SPI_DREIF_bm)) {
        }
        SPI0.DATA = frame[i];
    }
    while (!(SPI0.INTFLAGS & SPI_TXCIF_bm)) {
    }
}

int main(void)
{
    _PROTECTED_WRITE(CLKCTRL.MCLKCTRLB, 0);
    PORTA.OUTCLR = PIN1_bm | PIN3_bm;
    PORTA.DIRSET = PIN1_bm | PIN3_bm;
    SPI0.CTRLB = SPI_BUFEN_bm | SPI_SSD_bm;
    SPI0.CTRLA = SPI_ENABLE_bm | SPI_MASTER_bm | SPI_CLK2X_bm | SPI_PRESC_DIV16_gc;

    // Establish a low latch interval before the first RGB frame.
    _delay_ms(10);
    uint8_t phase = 0;
    for (;;) {
        prepare_frame(phase++);
        show_frame();
        _delay_ms(22);
    }
}
