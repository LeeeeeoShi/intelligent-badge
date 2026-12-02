package dev.intelligentbadge.companion;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Insets;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.ConnectivityManager;
import android.net.LinkAddress;
import android.net.LinkProperties;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.provider.Settings;
import android.view.View;
import android.view.WindowInsets;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;

import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.util.TimeZone;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final int PICK_MEDIA = 101;
    private static final int INK = 0xffedf0ff;
    private static final int MUTED = 0xffb9c3de;
    private static final int ACCENT = 0xffb5c6ff;
    private static final int BACKGROUND = 0xff0d121f;
    private static final String[] SLOTS = {"图片 1", "图片 2", "循环短片"};

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private TextView deviceStatus;
    private TextView mediaStatus;
    private Spinner slots;
    private Button pick;
    private Button upload;
    private Button check;
    private Button sync;
    private Button settings;
    private BadgePreview preview;
    private ProgressBar uploadProgress;
    private BadgeLink link;
    private BadgeMedia.Prepared prepared;
    private boolean busy;
    private boolean uploadFailed;
    private int selectedSlot;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        selectedSlot = state == null ? 0 : state.getInt("slot");
        try {
            link = new BadgeLink(new URL("http://192.168.4.1"), this::openOnBadgeWifi);
        } catch (IOException error) {
            throw new IllegalStateException(error);
        }
        buildScreen();
    }

    private void buildScreen() {
        ScrollView scrolling = new ScrollView(this);
        scrolling.setBackgroundColor(BACKGROUND);
        scrolling.setFillViewport(true);
        if (Build.VERSION.SDK_INT >= 30) {
            scrolling.setOnApplyWindowInsetsListener((view, windowInsets) -> {
                Insets insets = windowInsets.getInsets(WindowInsets.Type.systemBars()
                        | WindowInsets.Type.displayCutout());
                view.setPadding(insets.left, insets.top, insets.right, insets.bottom);
                return WindowInsets.CONSUMED;
            });
        }

        LinearLayout body = column();
        body.setPadding(dp(20), dp(14), dp(20), dp(24));
        ScrollView.LayoutParams bodyParams = new ScrollView.LayoutParams(-1, -2);
        scrolling.addView(body, bodyParams);
        TextView title = text("智能吧唧", 26, INK);
        title.setTypeface(null, Typeface.BOLD);
        title.setAccessibilityHeading(true);
        add(body, title, 0);

        LinearLayout connection = card();
        TextView connectionTitle = text("连接吧唧", 18, INK);
        connectionTitle.setAccessibilityHeading(true);
        add(connection, connectionTitle, 0);
        add(connection, text("长按吧唧按键约两秒，在系统 Wi-Fi 中加入 Badge-Lite 热点。密码显示在吧唧屏幕上。", 14, MUTED), 8);
        settings = button("打开 Wi-Fi 设置", false);
        settings.setOnClickListener(view -> startActivity(new Intent(Settings.ACTION_WIFI_SETTINGS)));
        add(connection, settings, 12);
        LinearLayout commands = new LinearLayout(this);
        check = button("检查连接", false);
        sync = button("同步时间", false);
        check.setOnClickListener(view -> request("已连接 Lite", () -> link.check()));
        sync.setOnClickListener(view -> request("设备时间已同步",
                () -> link.syncTime(System.currentTimeMillis(), TimeZone.getDefault())));
        commands.addView(check, new LinearLayout.LayoutParams(0, -2, 1));
        LinearLayout.LayoutParams second = new LinearLayout.LayoutParams(0, -2, 1);
        second.setMarginStart(dp(8));
        commands.addView(sync, second);
        add(connection, commands, 8);
        deviceStatus = text("等待连接设备", 13, MUTED);
        deviceStatus.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        add(connection, deviceStatus, 8);
        add(body, connection, 18);

        LinearLayout media = card();
        TextView mediaTitle = text("圆屏素材", 18, INK);
        mediaTitle.setAccessibilityHeading(true);
        add(media, mediaTitle, 0);
        TextView slotLabel = text("保存位置", 13, MUTED);
        slots = new Spinner(this, Spinner.MODE_DROPDOWN);
        slots.setId(View.generateViewId());
        slotLabel.setLabelFor(slots.getId());
        slots.setMinimumHeight(dp(48));
        ArrayAdapter<String> choices = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, SLOTS);
        choices.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        slots.setAdapter(choices);
        slots.setSelection(selectedSlot);
        slots.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener() {
            @Override public void onItemSelected(android.widget.AdapterView<?> parent, View view,
                                                 int position, long id) {
                if (isClip(position) != isClip(selectedSlot)) {
                    prepared = null;
                    uploadFailed = false;
                    preview.show(null, isClip(position));
                    mediaStatus.setText(isClip(position) ? "使用视频开头最多 3 秒，静音循环。" : "");
                }
                selectedSlot = position;
                updateControls();
            }
            @Override public void onNothingSelected(android.widget.AdapterView<?> parent) {}
        });
        add(media, slotLabel, 12);
        add(media, slots, 0);
        preview = new BadgePreview();
        preview.show(null, isClip(selectedSlot));
        add(media, preview, 4, dp(186));
        pick = button("选取图片", false);
        pick.setOnClickListener(view -> chooseMedia());
        add(media, pick, 10);
        upload = button("上传到吧唧", true);
        upload.setOnClickListener(view -> uploadPrepared());
        add(media, upload, 8);
        uploadProgress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        uploadProgress.setVisibility(View.GONE);
        uploadProgress.setMax(100);
        add(media, uploadProgress, 4);
        mediaStatus = text(isClip(selectedSlot) ? "使用视频开头最多 3 秒，静音循环。" : "", 13, MUTED);
        mediaStatus.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        add(media, mediaStatus, 8);
        add(body, media, 20);
        setContentView(scrolling);
        updateControls();
    }

    @SuppressWarnings("deprecation") // Take a snapshot only on user-initiated requests.
    private HttpURLConnection openOnBadgeWifi(URL destination) throws IOException {
        ConnectivityManager manager = getSystemService(ConnectivityManager.class);
        for (Network network : manager.getAllNetworks()) {
            NetworkCapabilities capabilities = manager.getNetworkCapabilities(network);
            if (capabilities == null || !capabilities.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) continue;
            LinkProperties properties = manager.getLinkProperties(network);
            if (properties == null) continue;
            for (LinkAddress address : properties.getLinkAddresses()) {
                byte[] ip = address.getAddress().getAddress();
                if (ip.length == 4 && (ip[0] & 255) == 192 && (ip[1] & 255) == 168 && ip[2] == 4) {
                    return (HttpURLConnection) network.openConnection(destination, Proxy.NO_PROXY);
                }
            }
        }
        throw new BadgeLink.DeviceError("请先在系统设置里加入吧唧的 Wi-Fi。");
    }

    private void chooseMedia() {
        String mime = isClip(selectedSlot) ? "video/*" : "image/*";
        if (Build.VERSION.SDK_INT >= 33) {
            Intent picker = new Intent(MediaStore.ACTION_PICK_IMAGES).setType(mime);
            try {
                startActivityForResult(picker, PICK_MEDIA);
                return;
            } catch (ActivityNotFoundException unavailable) {
                // AOSP devices may omit the system photo picker.
            }
        }
        Intent documents = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                .addCategory(Intent.CATEGORY_OPENABLE).setType(mime);
        try {
            startActivityForResult(documents, PICK_MEDIA);
        } catch (ActivityNotFoundException unavailable) {
            mediaStatus.setText("这台手机没有可用的素材选择器。");
        }
    }

    @Override
    protected void onActivityResult(int code, int result, Intent output) {
        super.onActivityResult(code, result, output);
        if (code != PICK_MEDIA || result != RESULT_OK || output == null || output.getData() == null) return;
        boolean clip = isClip(selectedSlot);
        busy = true;
        uploadFailed = false;
        prepared = null;
        preview.show(null, clip);
        mediaStatus.setText("正在裁切素材…");
        updateControls();
        worker.execute(() -> {
            try {
                BadgeMedia.Prepared item = BadgeMedia.prepare(getApplicationContext(), output.getData(), clip);
                complete(() -> {
                    prepared = item;
                    preview.show(item.preview, clip);
                    if (clip) {
                        double seconds = (double) item.frames / BadgePacket.CLIP_FPS;
                        mediaStatus.setText(String.format(java.util.Locale.getDefault(),
                                "已裁切 %.1f 秒 · 静音循环", seconds));
                    } else {
                        mediaStatus.setText("素材已准备好。");
                    }
                });
            } catch (IOException | RuntimeException error) {
                complete(() -> mediaStatus.setText(error instanceof IOException && error.getMessage() != null
                        ? error.getMessage() : "无法读取此素材，请换一张图片或一个 MP4 短片。"));
            }
        });
    }

    private void uploadPrepared() {
        BadgeMedia.Prepared item = prepared;
        if (busy || item == null) return;
        final int target = selectedSlot;
        busy = true;
        uploadFailed = false;
        uploadProgress.setProgress(0);
        uploadProgress.setVisibility(View.VISIBLE);
        updateControls();
        mediaStatus.setText("正在检查连接…");
        worker.execute(() -> {
            try {
                link.upload(item.data, target, percent -> runOnUiThread(() -> {
                    if (isDestroyed()) return;
                    uploadProgress.setProgress(percent);
                    mediaStatus.setText(percent == 100 ? getString(R.string.waiting_for_save)
                            : getString(R.string.upload_percent, percent));
                }));
                complete(() -> {
                    deviceStatus.setText(getString(R.string.saved_slot, SLOTS[target]));
                    mediaStatus.setText(getString(R.string.saved_note));
                });
            } catch (IOException error) {
                complete(() -> {
                    uploadFailed = true;
                    mediaStatus.setText(error instanceof BadgeLink.DeviceError ? error.getMessage()
                            : getString(R.string.upload_interrupted));
                });
            }
        });
    }

    private interface Operation {
        void run() throws IOException;
    }

    private void request(String success, Operation operation) {
        if (busy) return;
        busy = true;
        deviceStatus.setText(R.string.device_connecting);
        updateControls();
        worker.execute(() -> {
            try {
                operation.run();
                complete(() -> deviceStatus.setText(success));
            } catch (BadgeLink.DeviceError error) {
                complete(() -> deviceStatus.setText(error.getMessage()));
            } catch (IOException error) {
                complete(() -> deviceStatus.setText("连接中断。请确认吧唧热点还开着，再重试。"));
            }
        });
    }

    private void complete(Runnable update) {
        runOnUiThread(() -> {
            if (isDestroyed()) return;
            busy = false;
            uploadProgress.setVisibility(View.GONE);
            update.run();
            updateControls();
        });
    }

    private void updateControls() {
        check.setEnabled(!busy);
        sync.setEnabled(!busy);
        settings.setEnabled(!busy);
        slots.setEnabled(!busy);
        pick.setEnabled(!busy);
        pick.setText(isClip(selectedSlot) ? "选取视频" : "选取图片");
        upload.setEnabled(!busy && prepared != null);
        upload.setText(uploadFailed ? R.string.retry_upload : R.string.upload_to_badge);
    }

    private static boolean isClip(int slot) {
        return slot == 2;
    }

    @Override
    protected void onSaveInstanceState(Bundle state) {
        state.putInt("slot", selectedSlot);
        super.onSaveInstanceState(state);
    }

    @Override
    protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }

    private LinearLayout column() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        return layout;
    }

    private LinearLayout card() {
        LinearLayout card = column();
        card.setPadding(dp(17), dp(16), dp(17), dp(16));
        card.setBackground(surface(0xff181f31, 0xff2a3650, 22));
        return card;
    }

    private TextView text(String label, int size, int color) {
        TextView view = new TextView(this);
        view.setText(label);
        view.setTextSize(size);
        view.setTextColor(color);
        view.setLineSpacing(dp(2), 1);
        return view;
    }

    private Button button(String label, boolean primary) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextColor(new ColorStateList(new int[][]{new int[]{-android.R.attr.state_enabled}, {}},
                new int[]{0xff989fb7, primary ? 0xff161f3b : INK}));
        button.setMinimumHeight(dp(48));
        button.setPadding(dp(10), dp(9), dp(10), dp(9));
        GradientDrawable fill = surface(primary ? ACCENT : 0xff262f49, Color.TRANSPARENT, 12);
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(0x3398aaff), fill, null));
        return button;
    }

    private GradientDrawable surface(int fill, int stroke, int radius) {
        GradientDrawable background = new GradientDrawable();
        background.setColor(fill);
        background.setStroke(dp(1), stroke);
        background.setCornerRadius(dp(radius));
        return background;
    }

    private void add(LinearLayout parent, View child, int top) {
        add(parent, child, top, -2);
    }

    private void add(LinearLayout parent, View child, int top, int height) {
        LinearLayout.LayoutParams layout = new LinearLayout.LayoutParams(-1, height);
        layout.topMargin = dp(top);
        parent.addView(child, layout);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private final class BadgePreview extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        private final RectF bounds = new RectF();
        private final Path mask = new Path();
        private Bitmap artwork;
        private RadialGradient background;
        private boolean clip;

        BadgePreview() {
            super(MainActivity.this);
            setContentDescription("圆屏裁切预览");
        }

        void show(Bitmap artwork, boolean clip) {
            this.artwork = artwork;
            this.clip = clip;
            invalidate();
        }

        @Override
        protected void onSizeChanged(int width, int height, int previousWidth, int previousHeight) {
            super.onSizeChanged(width, height, previousWidth, previousHeight);
            float midX = width / 2f;
            float midY = height / 2f;
            float radius = Math.max(0, Math.min(midX, midY) - dp(3));
            bounds.set(midX - radius, midY - radius, midX + radius, midY + radius);
            background = radius == 0 ? null
                    : new RadialGradient(midX + radius * 0.4f, midY - radius * 0.65f,
                            radius * 1.7f, 0xff2f3268, 0xff070b14, Shader.TileMode.CLAMP);
            mask.reset();
            mask.addCircle(midX, midY, radius, Path.Direction.CW);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            if (bounds.isEmpty()) return;
            final float midX = bounds.centerX();
            final float midY = bounds.centerY();
            final float radius = bounds.width() / 2f;
            if (artwork == null) {
                paint.setShader(background);
                canvas.drawCircle(midX, midY, radius, paint);
                paint.setShader(null);
                paint.setColor(ACCENT);
                paint.setTextSize(dp(14));
                paint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(clip ? "短片预览" : "图片预览", midX, midY + dp(5), paint);
            } else {
                int saved = canvas.save();
                canvas.clipPath(mask);
                canvas.drawBitmap(artwork, null, bounds, paint);
                canvas.restoreToCount(saved);
            }
            paint.setColor(0xff646e9b);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(dp(1));
            canvas.drawCircle(midX, midY, radius, paint);
            paint.setStyle(Paint.Style.FILL);
        }
    }
}
