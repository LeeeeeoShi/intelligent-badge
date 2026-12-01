"""Prepare the ESP-IDF 6.1.1 A2DP demonstration with a quiet test tone."""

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
    patched, matches = re.subn(callback_pattern, CALLBACK, original, flags=re.DOTALL)
    if matches != 1:
        parser.error("Expected the audio callback from the ESP-IDF 6.1.1 example.")
    shutil.copytree(
        example, output, ignore=shutil.ignore_patterns("build", "sdkconfig", "sdkconfig.old")
    )
    (output / main_file).write_text(patched)
    with (output / "sdkconfig.defaults").open("a") as config:
        config.write("\nCONFIG_LIBC_NEWLIB=y\n")
    print(f"Prepared {output}")


if __name__ == "__main__":
    main()
