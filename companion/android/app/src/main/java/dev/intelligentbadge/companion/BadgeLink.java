package dev.intelligentbadge.companion;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.TimeZone;
import java.util.function.IntConsumer;

final class BadgeLink {
    static final class DeviceError extends IOException {
        private static final long serialVersionUID = 1L;

        DeviceError(String message) {
            super(message);
        }
    }

    interface ConnectionFactory {
        HttpURLConnection open(URL url) throws IOException;
    }

    private static final int PAGE_LIMIT = 16 * 1024;
    private final URL endpoint;
    private final ConnectionFactory factory;

    BadgeLink(URL endpoint, ConnectionFactory factory) {
        this.endpoint = endpoint;
        this.factory = factory;
    }

    void check() throws IOException {
        String page = new String(request("/", null, null), StandardCharsets.UTF_8);
        if (!page.contains("<title>智能吧唧 Lite</title>") || !page.contains("/upload?slot=")) {
            throw new DeviceError("没有找到 Lite 样机。请确认手机已加入吧唧的 Wi-Fi。");
        }
    }

    void upload(byte[] data, int slot, IntConsumer progress) throws IOException {
        if (slot < 0 || slot > 2) throw new IllegalArgumentException("Invalid slot");
        check();
        request("/upload?slot=" + slot, data, progress);
    }

    void syncTime(long epochMillis, TimeZone zone) throws IOException {
        check();
        final long epoch = epochMillis / 1000;
        final int offset = zone.getOffset(epochMillis) / 60_000;
        request("/time?epoch=" + epoch + "&offset=" + offset, new byte[0], null);
    }

    private byte[] request(String path, byte[] body, IntConsumer progress) throws IOException {
        HttpURLConnection connection = factory.open(new URL(endpoint, path));
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(8000);
            connection.setReadTimeout(body != null && body.length > 0 ? 120_000 : 15_000);
            connection.setUseCaches(false);
            if (body != null) {
                connection.setRequestMethod("POST");
                connection.setRequestProperty("X-Badge", "lite");
                connection.setRequestProperty("Content-Type", "application/octet-stream");
                connection.setDoOutput(true);
                connection.setFixedLengthStreamingMode(body.length);
                try (OutputStream writer = connection.getOutputStream()) {
                    int reported = -5;
                    for (int written = 0; written < body.length;) {
                        final int count = Math.min(32768, body.length - written);
                        writer.write(body, written, count);
                        written += count;
                        final int percent = (int) (100L * written / body.length);
                        if (progress != null && (percent >= reported + 5 || written == body.length)) {
                            reported = percent;
                            progress.accept(percent);
                        }
                    }
                }
            }

            final int code = connection.getResponseCode();
            if (code != 200) {
                throw new DeviceError(code == 400 ? "设备未完整收到素材，请保持连接后重试。"
                        : "设备没有接受请求，请检查连接（HTTP " + code + "）。");
            }
            try (InputStream reader = connection.getInputStream()) {
                ByteArrayOutputStream buffer = new ByteArrayOutputStream();
                byte[] chunk = new byte[2048];
                for (int count; (count = reader.read(chunk)) != -1;) {
                    if (buffer.size() + count > PAGE_LIMIT) throw new DeviceError("设备响应不符合预期。");
                    buffer.write(chunk, 0, count);
                }
                return buffer.toByteArray();
            }
        } finally {
            connection.disconnect();
        }
    }
}
