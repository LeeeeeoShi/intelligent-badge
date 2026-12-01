package dev.intelligentbadge.companion;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.zip.CRC32;

final class BadgePacket {
    static final int SIZE = 360;
    static final int CLIP_FPS = 6;
    static final int MAX_FRAMES = 18;
    private static final int HEADER_BYTES = 16;
    private static final int FRAME_BYTES = 2 * SIZE * SIZE;

    private final byte[] data;
    private final CRC32 crc = new CRC32();
    private final int frames;
    private int nextFrame;

    BadgePacket(int frames) {
        if (frames < 1 || frames > MAX_FRAMES) throw new IllegalArgumentException("Invalid frame count");
        this.frames = frames;
        data = new byte[HEADER_BYTES + frames * FRAME_BYTES];
    }

    void append(int[] argb) {
        if (argb.length != SIZE * SIZE || nextFrame >= frames) {
            throw new IllegalArgumentException("Invalid frame");
        }
        final int start = HEADER_BYTES + nextFrame * FRAME_BYTES;
        int cursor = start;
        for (int pixel : argb) {
            final int r = (pixel >>> 16) & 255;
            final int g = (pixel >>> 8) & 255;
            final int b = pixel & 255;
            data[cursor++] = (byte) ((r & 0xf8) | (g >>> 5));
            data[cursor++] = (byte) (((g & 0x1c) << 3) | (b >>> 3));
        }
        crc.update(data, start, FRAME_BYTES);
        nextFrame++;
    }

    byte[] finish() {
        if (nextFrame != frames) throw new IllegalStateException("Incomplete packet");
        ByteBuffer header = ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN);
        header.put(new byte[]{'B', 'D', 'G', '1', (byte) frames,
                (byte) (frames == 1 ? 0 : CLIP_FPS), 0, 0});
        header.putInt(frames * FRAME_BYTES);
        header.putInt((int) crc.getValue());
        return data;
    }
}
