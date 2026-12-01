"""Prepare the ESP-IDF 6.1.1 A2DP source for a tone or a wired PCM input."""

import argparse
from pathlib import Path
import re
import shutil


CALLBACK = """/* Low-level stereo test tone for bench pairing tests. */
static int32_t bt_app_a2d_data_cb(uint8_t *data, int32_t len)
{
    if (data == NULL || len <= 0) {
        return 0;
    }
    static unsigned phase;
    for (int32_t offset = 0; offset + 3 < len; offset += 4) {
        const int ramp = phase <= 50 ? (int)phase : 100 - (int)phase;
        const uint16_t sample = (uint16_t)(ramp * 16 - 400);
        data[offset] = data[offset + 2] = (uint8_t)sample;
        data[offset + 1] = data[offset + 3] = (uint8_t)(sample >> 8);
        phase = (phase + 1) % 100;
    }
    return len - len % 4;
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--idf", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pcm-i2s", action="store_true",
                        help="read 44.1 kHz stereo PCM on an ESP32-WROOM-32E")
    args = parser.parse_args()

    example = args.idf.resolve() / "examples/bluetooth/bluedroid/classic_bt/a2dp_source"
    output = args.output.resolve()
    if output == example or example in output.parents or output.exists():
        parser.error("Output must be a new directory outside the IDF example.")

    main_file = Path("main/main.c")
    original = (example / main_file).read_text()
    callback_pattern = (
        r"/\* generate some random noise to simulate source audio \*/\s*"
        r"static int32_t bt_app_a2d_data_cb\(uint8_t \*data, int32_t len\)\s*\{.*?\n\}"
    )
    callback = CALLBACK
    if args.pcm_i2s:
        callback = """static int32_t bt_app_a2d_data_cb(uint8_t *data, int32_t len)
{
    return badge_pcm_input_read(data, len);
}"""
    patched, matches = re.subn(callback_pattern, callback, original, flags=re.DOTALL)
    if matches != 1:
        parser.error("Expected the audio callback from the ESP-IDF 6.1.1 example.")
    if args.pcm_i2s:
        replacements = [
            ('#include "bt_app_core.h"', '#include "bt_app_core.h"\n#include "pcm_input.h"'),
            ("void app_main(void)\n{", "void app_main(void)\n{\n    badge_pcm_input_init();"),
            ('"ESP_A2DP_SRC"', '"Badge Pro"'),
            ("ESP_A2D_SBC_CIE_CH_MODE_MONO; // Joint Stereo --> Mono",
             "ESP_A2D_SBC_CIE_CH_MODE_JOINT_STEREO;"),
        ]
        for before, after in replacements:
            if patched.count(before) != 1:
                parser.error(f"Expected exactly one occurrence of {before!r} in IDF 6.1.1.")
            patched = patched.replace(before, after)
        start = patched.index("    case APP_AV_MEDIA_STATE_STARTED: {")
        end = patched.index("    case APP_AV_MEDIA_STATE_STOPPING: {", start)
        patched = patched[:start] + "    case APP_AV_MEDIA_STATE_STARTED:\n        break;\n" + patched[end:]
        patched, count = re.subn(r"^.*s_intv_cnt.*\n", "", patched, flags=re.MULTILINE)
        if count != 2:
            parser.error("Expected the upstream A2DP timeout counter.")
    shutil.copytree(
        example, output, ignore=shutil.ignore_patterns("build", "sdkconfig", "sdkconfig.old")
    )
    (output / main_file).write_text(patched)
    if args.pcm_i2s:
        for name in ("pcm_input.c", "pcm_input.h"):
            shutil.copy2(Path(__file__).with_name(name), output / "main")
        cmake = output / "main/CMakeLists.txt"
        text = cmake.read_text()
        cmake.write_text(text.replace('"main.c"', '"main.c" "pcm_input.c"')
                         .replace("PRIV_REQUIRES bt", "PRIV_REQUIRES bt esp_driver_i2s"))
    with (output / "sdkconfig.defaults").open("a") as config:
        config.write("\nCONFIG_LIBC_NEWLIB=y\n")
    print(f"Prepared {output}")


if __name__ == "__main__":
    main()
