package dev.intelligentbadge.companion;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ImageDecoder;
import android.graphics.Paint;
import android.graphics.RectF;
import android.media.MediaMetadataRetriever;
import android.net.Uri;

import java.io.IOException;

final class BadgeMedia {
    static final class Prepared {
        final byte[] data;
        final Bitmap preview;
        final int frames;

        Prepared(byte[] data, Bitmap preview, int frames) {
            this.data = data;
            this.preview = preview;
            this.frames = frames;
        }
    }

    static Prepared prepare(Context context, Uri uri, boolean clip) throws IOException {
        if (clip) return prepareClip(context, uri);

        ImageDecoder.Source input = ImageDecoder.createSource(context.getContentResolver(), uri);
        Bitmap decoded = ImageDecoder.decodeBitmap(input, (decoder, info, source) -> {
            decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
            final int edge = Math.max(info.getSize().getWidth(), info.getSize().getHeight());
            decoder.setTargetSampleSize(Math.max(1, (edge + 2047) / 2048));
        });
        try {
            BadgePacket packet = new BadgePacket(1);
            Bitmap preview = addFrame(packet, decoded);
            return new Prepared(packet.finish(), preview, 1);
        } finally {
            decoded.recycle();
        }
    }

    private static Prepared prepareClip(Context context, Uri uri) throws IOException {
        MediaMetadataRetriever video = new MediaMetadataRetriever();
        try {
            video.setDataSource(context, uri);
            long duration = Long.parseLong(metadata(video, MediaMetadataRetriever.METADATA_KEY_DURATION));
            if (duration < 334) throw new IOException("请选择至少 0.34 秒的视频。");

            final int width = Integer.parseInt(metadata(video, MediaMetadataRetriever.METADATA_KEY_VIDEO_WIDTH));
            final int height = Integer.parseInt(metadata(video, MediaMetadataRetriever.METADATA_KEY_VIDEO_HEIGHT));
            if (width <= 0 || height <= 0) throw new IOException("设备无法读取视频尺寸。");
            final double scale = Math.min(1, 1280.0 / Math.max(width, height));
            final int count = (int) (Math.min(duration, 3000) * BadgePacket.CLIP_FPS / 1000);
            BadgePacket packet = new BadgePacket(count);
            Bitmap thumbnail = null;
            for (int index = 0; index < count; index++) {
                if (Thread.currentThread().isInterrupted()) throw new IOException("素材处理已中断。");
                final long timeUs = (2L * index + 1) * 500_000 / BadgePacket.CLIP_FPS;
                Bitmap decoded = video.getScaledFrameAtTime(timeUs, MediaMetadataRetriever.OPTION_CLOSEST,
                        Math.max(1, (int) (width * scale)), Math.max(1, (int) (height * scale)));
                if (decoded == null) throw new IOException("设备无法读取视频画面，请试用 MP4。");
                try {
                    Bitmap frame = addFrame(packet, decoded);
                    if (thumbnail == null) thumbnail = frame;
                    else frame.recycle();
                } finally {
                    decoded.recycle();
                }
            }
            return new Prepared(packet.finish(), thumbnail, count);
        } finally {
            video.release();
        }
    }

    private static String metadata(MediaMetadataRetriever video, int key) throws IOException {
        String value = video.extractMetadata(key);
        if (value == null) throw new IOException("设备无法读取此视频。");
        return value;
    }

    private static Bitmap addFrame(BadgePacket packet, Bitmap source) {
        final int size = BadgePacket.SIZE;
        Bitmap frame = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(frame);
        canvas.drawColor(Color.BLACK);
        float scale = (float) size / Math.min(source.getWidth(), source.getHeight());
        final float width = source.getWidth() * scale;
        final float height = source.getHeight() * scale;
        RectF dest = new RectF((size - width) / 2, (size - height) / 2,
                (size + width) / 2, (size + height) / 2);
        canvas.drawBitmap(source, null, dest, new Paint(Paint.FILTER_BITMAP_FLAG));
        int[] pixels = new int[size * size];
        frame.getPixels(pixels, 0, size, 0, 0, size, size);
        packet.append(pixels);
        return frame;
    }
}
