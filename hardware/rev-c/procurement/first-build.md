# Rev C 首轮装机采购单

先按已找到的型号装两套台架，量产外形继续走大屏窄边框。以下数量按一台 Lite 和一组 Pro 联调台架计算。带裸屏的量产成本仍在[含各数量档的成本工作簿](智能吧唧_RevC_采购BOM.xlsx)记录。

| 买什么 | 数量 | 用在哪 |
| --- | ---: | --- |
| 立信 LS021I02-QS-V1，原生 QSPI、16P、非触控 360×360 | 2 | Lite 主样与备样。使用现有 16P 针脚表、转接板和固件。 [屏规格书](https://pdf.lessonsd.com/download.php?id=56) |
| ESP32-S3-DevKitC-1-N16R8 | 2 | 一块烧 Lite，一块给 Pro 直连耳机台架输出 PCM。16 MB Flash、8 MB Octal PSRAM。 [乐鑫开发板手册](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html) |
| LSM6DS3TR-C 低压 I²C 转接模块 | 1 | Lite 雪花和流光。可以买便宜的同芯片转接模块，现成参考是 Adafruit 4503。 [ST 芯片规格](https://www.st.com/en/mems-and-sensors/lsm6ds3tr-c.html) · [转接模块参考](https://www.adafruit.com/product/4503) |
| FH12-16S-0.5SH、16P 0.5 mm 转接或仓库 KiCad 转接板 | 2 | Lite 的样屏座。核对实际排线触点面和 Pin 1。 [Hirose 规格](https://www.hirose.com/en/product/p/CL0528-0009-1-98) |
| 瞬时按键、短线与台架电源 | 1 套 | Lite 用单键开热点和翻内容。屏 VCC 典型 2.8 V，背光单独限流 80 mA，和主板共地。 |
| 微雪 ESP32-S3-Touch-LCD-2.1 平面款 28169 | 1 | Pro 桌面触控、480×480、QMI8658 与 UI 验证。厂家整板盖板 Ø75 mm、有效显示 Ø53.28 mm，仅作台架。 [微雪官方文档与尺寸](https://docs.waveshare.com/ESP32-S3-Touch-LCD-2.1#dimensions) · [国内商品页](https://www.waveshare.net/shop/ESP32-S3-Touch-LCD-2.1.htm) |
| ESP32-DevKitC V4，ESP32-WROOM-32E 版 | 1 | 和第二块 S3 通过 I²S 接线，测试电子徽章直接给耳机发声。关闭手机蓝牙后验收。 [乐鑫型号表](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) |
| Tailor Pixels TOH022XRT-01C，2.2 英寸 AMOLED 480×480 | 2 | Pro／Ultra 可穿戴屏，先按公开外形做干装。玻璃 57.396 × 57.796 × 0.748 mm，亮屏 Ø55.296 mm。首样醒屏仍需匹配转板、供电和初始化。 [厂商产品页](https://tailorpixels.com/product/2-2-inch-round-touch-amoled-480x480-mipi-qspi-spi/) |
| PETG、可移除的压边软垫 | 1 套 | 试装 Lite 面壳、后壳及 Pro 新前框。软垫贴座面，留出排线、触控和防呆位置。 [模型与打印](../mechanical/README.md) |

首轮按这些器件推进，遇到装配或性能不合格再换对应件。微雪自带触控、IMU 和 RTC，桌面 Pro 少买传感器。窄边 Pro 干装采用 2.2 英寸面板和 Ø60.30 mm 前框，同心可见边框 2.802 mm。保留原本六触点底座方案，背部磁吸只用于吸附定位。
