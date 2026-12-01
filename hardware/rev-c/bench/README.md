# Rev C 台架验证

## 大屏

硬件按[屏的实际针脚表](../electrical/interface.md)接立信原生 QSPI 16P 样屏。先将 LCD 背光保持关闭。确认逻辑电压、FPC 触点面和 Pin 1，再执行 `cd lite-display`、`idf.py set-target esp32s3` 和 `idf.py build`。`idf.py -p 实际串口 flash monitor` 用于插在 USB 上的开发板。用限流电源逐步点背光。默认 20 MHz 便于点亮；改主程序中的时钟频率并重编译，可用短走线台架逐级测 32 和 40 MHz，供应商确认的稳定时钟为上限。通用 GC9B72 初始化能起点屏验证，生产导入供应商表并重测。

测试图由 DMA 分条写入。二进制帧号位于画面上缘中央。用高帧率录像验证可见帧号、拖影和撕裂，串口每约两秒打印完成传输的帧数，用于定位总线瓶颈。

本地已用 ESP-IDF 6.1.1 编译 ESP32-S3 点屏例程。未接屏烧录，屏帧率和显示效果待样品验证。

## 蓝牙耳机

在已加载 ESP-IDF 6.1.1 的终端，从本目录运行 `python3 prepare_a2dp.py --idf "$IDF_PATH" --output /tmp/badge-a2dp-bench`。脚本复制[官方 A2DP Source 示例](https://github.com/espressif/esp-idf/tree/v6.1.1/examples/bluetooth/bluedroid/classic_bt/a2dp_source)，并用低幅度测试音替换其随机噪声回调。进入输出目录，执行 `idf.py set-target esp32` 或 `idf.py set-target esp32s31`，在 `idf.py menuconfig` 的 `A2DP Example Configuration` 填耳机广播名，再编译烧录。耳机置于桌面，确认耳机能进入配对，再关闭手机蓝牙。记录首次连接、关机重连和回盒。参考例以演示循环验证链路，耳机必须在发现时报告例程所需的蓝牙服务类别。产品固件还需用户选择、配对持久化、I²S 或内部 PCM 音频输入、静音和口型同步。

低音量测试音版本已在 ESP32 目标编译通过。S31 目标和耳机实物待验证。

## Pro 有线 PCM 到蓝牙耳机

1. 使用 ESP32-S3 DevKitC-1 和 ESP32-WROOM-32E DevKitC。各自 USB 供电，仅共 GND。将 S3 GPIO2／21／18 分别连 32E GPIO27／25／26。测点分别是 BCLK、WS、DATA。接法见[Rev C 电气接口](../electrical/interface.md#pro-两套可比较接法)。
2. S3 端从 `pcm-transmit` 执行 `idf.py set-target esp32s3` 和烧录。它发送 44.1 kHz、16 位双声道 I²S，低幅度 441 Hz 测试音左右交替。
3. 32E 端用 `python3 prepare_a2dp.py --idf "$IDF_PATH" --output /tmp/badge-a2dp-pcm --pcm-i2s`。进入输出目录，`idf.py set-target esp32`，在 `menuconfig` 填耳机广播名称，再烧板。选支持 44.1 kHz 联合立体声 SBC 的耳机。PCM 欠载时填充静音。先确认左右交替符合预期，再测重连及与屏幕并发。
4. 微雪 28169 用[原厂 ESP-IDF 测试工程](https://docs.waveshare.com/ESP32-S3-Touch-LCD-2.1/ESP-IDF)单独验证其 RGB 显示和触控。其扩展口分配与裸 S3 不同，台架的三根 I²S 线接裸 S3 开发板。

## 确认整机后记录

| 编号 | 不能只看串口的项目 | 样本／通过条件 | 结果 |
| --- | --- | --- | --- |
| D1 | 纯刷屏 | Lite、Pro 各两屏，点亮 30 分钟，记录写时钟、花屏、重复帧与实际可见帧率 | 待实物 |
| D2 | 最宽可见边框 | 左、右、顶部、FPC 侧和最大点实测 ≤3 mm，照片附卡尺比例 | 待实物 |
| A1 | 耳机私密路由 | AirPods 加两款其他品牌，手机蓝牙关闭，配对、播放、重连、重置。断开无扬声器外泄 | 待实物 |
| A2 | 显示、触控、Wi-Fi、耳机并发 | 10 分钟测试，动态内容 ≥30 fps，触控 P95 ≤80 ms。记录中断次数、口型差、温升和电压 | 待实物 |
| P1 | 底座接点与隔离 | 六针压程、正反防呆、拔出先切电、短路保护、数据默认隔离、维修启用和灯带满亮 | 待实物 |
| P2 | 装壳和佩戴 | 背盖、尾排、PC 或触控盖板、磁吸与天线、背夹、加热台贴装和音腔 | 待实物 |
