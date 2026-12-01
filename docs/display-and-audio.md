# 量产圆屏、交互与耳机选型

2026-12-01。适用于 Lite / Pro 2.1–2.2 英寸级大圆屏共板评估。

## 圆屏采购

Lite 台架询立信 LS021I02-QS-V1，2.1 英寸、360 × 360、原生 QSPI、非触控，量产补询短下巴变体。Pro 和 Ultra 窄边首轮询 Tailor Pixels TOH022XRT-01C，2.2 英寸、480 × 480、有效区 Ø55.296 mm，ICNA3312 与 FT3269 触控。雅克斯 2.1 英寸 QSPI 触控继续作为低成本备选。两档台架各询两片，从[拿样清单](../hardware/rev-c/procurement/display-sourcing.md)跟踪供应渠道和规格。

2.1 英寸方案的画面约 Ø52.92 mm，立信模组的排线侧最远点约距画面中心 29.62 mm。按厂商遮边建议 Ø52.32 mm 开窗，最大边框 3 mm 对应半径 29.16 mm。先查短下巴 LCD 的供货，另询 2.2 英寸级、有效区约 Ø55.30 mm 的 AMOLED 和不装触控的变体。以实际 QSPI 料号、盖板图和报价判定。从 [STEP／STL 与尺寸检查](../hardware/rev-c/mechanical/README.md) 看台架配合。 [立信原图](https://pdf.lessonsd.com/download.php?id=56) · [Tailor Pixels 2.2 英寸圆屏](https://tailorpixels.com/product/2-2-inch-round-touch-amoled-480x480-mipi-qspi-spi/)

## 屏、壳和主板怎么改

1. 先拿实物再定前壳。按玻璃、触控盖板、尾排、外廓公差和装配应力做叠图，计算从通电画面至壳缘的最大距离。量产要求 ≤3 mm，实物未通过前用 Rev C 试装件调试。
2. Lite 用非触控屏和透明盖片，Pro 用电容触控。装配尺寸按屏和盖板分档确定，优先共用后盖和底座定位接口。前面从盖片背面遮住非显示区，保持卡扣在背侧。定位肩、猫耳和耳机接口随实际盖板边界复核。
3. 共用主板评估 QSPI，预留 CLK、CS、四条数据线、RESET 和 TE 同步脚。LCD 背光与 AMOLED 偏压按两种模组分别评估，多档共板时可选贴不同连接和供电。GC9B72NA 走 360 × 360，ICNA3312 走 480 × 480，上层照设备画布缩放。Pro 接 I²C 触控、INT 和 RESET，核对与 IMU 地址、逻辑电平和上拉。Lite 用实体键换图、切时钟和唤醒。保留单面回流，按实样电流重算亮屏峰值。
4. 后盖的磁吸只用来固定手机、支架或背夹。优先给非导电后盖预留可更换的平齐磁吸件，带绝缘覆盖，避让六针、防呆舌及天线。已有底座继续用六触点充电和内部跳线维护，磁吸件装好后也应能正确入座。手机背面用实物配对验证极性、拉脱和抗转，贴金属支架时也测 Wi‑Fi。无论采用标准环还是分段结构，均先核对配合区和样机无线表现。[Apple 磁吸配件指南](https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf) · [ESP32-S3 天线布局](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)

## 30 fps 和跟手验收

- **面板与整机分开测**。供应商标值 60 Hz 是面板扫描频率。动态画面要求整机每连续 2 秒至少显示 60 个不同帧。用高帧率相机读取画面上的帧号，同时记录 DMA 完成时间和可见迟滞，单独检查撕裂与重复帧。静态页面可按需刷新，低帧率原视频按其原有帧率播放，特效与交互层独立达到 30 fps。
- **刷新预算**。360 × 360 RGB565 一帧 259,200 字节，30 fps 纯像素需 7.78 MB/s。四线 QSPI 32–40 MHz 的理论带宽为 16–20 MB/s。按屏厂 FPC 和时序从较低时钟点亮，再测量可稳定工作的时钟。DMA 分块双缓冲，场景缓存在 PSRAM，优先使用有 DMA 能力的 SRAM 小块交替推屏；TE 引出时实测同步方式。视频解码、AI 音频和显示分队列。图片预解码，视频在手机预转码，统一限制可同时出现的粒子和动态角色层数。[乐鑫 ST77916 驱动](https://components.espressif.com/components/espressif/esp_lcd_st77916) · [SPI DMA 说明](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/spi_master.html)
- **并发压力测试**。每项连续 10 分钟，测试 Lite 30 fps 短视频叠加姿态动效，以及 Pro 动态角色播放、触控滑动、Wi-Fi 对话、扬声器或耳机播放。覆盖高亮、低电和贴手机磁吸工况。触控到首个可见反馈 P95 ≤80 ms，实体键 P95 ≤100 ms。每种输入至少 100 次，记录掉帧、音频断续和失触。可先缩减素材复杂度、粒子密度和后台上传速率，再重新跑同一验收。
- **量产确认**。上述阈值是出样验收条件。屏幕样品、样板、固件和整机并发实测通过后才锁定量产料号。

## Pro 和 Ultra 蓝牙耳机直连

吧唧是经典蓝牙 A2DP 音频发送端。用户在吧唧触控菜单扫描、配对、删除已配对耳机。吧唧内置麦克风收音，经 Wi-Fi 调用 AI 服务，回复由吧唧播放到耳机或内置扬声器。手机 App 可以配网、传素材和控制对话。耳机断开时暂停输出，切回扬声器需要用户确认。首版耳机负责播放。使用耳机麦克风需要另行验证 HFP Audio Gateway。[乐鑫经典蓝牙协议](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/classic-bt/profiles-protocols.html)

| 路线 | 变更 | 成本和约束 |
| --- | --- | --- |
| 首轮台架与共板候选 | ESP32-S3 负责显示、触控、Wi-Fi 和手机 BLE。选装 ESP32-WROOM-32E-N4 做 A2DP Source，Lite 省装。S3 经 I²S 输出 PCM，发射模组使用 I²S 从机接收，UART 负责配对及状态。先用两块开发板验证。 | 询价单独计发射模组、供电、安规相关验证、贴装与测试。入板前验证两套 2.4 GHz 无线共存、圆板可用面积、电池与背面磁吸件的射频影响，以及低电峰值压降。[乐鑫 S3 蓝牙架构](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/bt-architecture/overview.html) · [乐鑫 A2DP API 与例程](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/bluetooth/esp_a2dp.html) · [天线布局](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html) |
| 量产单模组候选 | ESP32-S31 可同时承接屏幕、联网与经典蓝牙音频。询有现货的带 PSRAM 模组和开发板，用同一块屏、角色素材及耳机实测后比价。 | 核对模组尺寸、供货、每档整机成本和功耗。两档同用 S31 时，Lite 仍可省装麦克风、功放和扬声器，并在出厂配置关闭音频功能。[乐鑫 ESP32-S31](https://www.espressif.com/en/products/socs/esp32-s31) · [A2DP API](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s31/api-reference/bluetooth/esp_a2dp.html) · [官方供货 FAQ](https://esp32-s31.espressif.com/en/faq) |

关闭手机蓝牙后，在吧唧上完成耳机配对、冷启动重连和本地音频播放。联网后实测按键 AI 对话，同时运行动态角色、触控和 Wi-Fi，用原有门槛验收 ≥30 fps、触控 P95 ≤80 ms。记录 A2DP 缓冲带来的口型同步偏差、静音生效时间和音频中断次数。耳机样本含 AirPods 和至少两款其他品牌型号，增加耳机回盒、手机抢连、低电和磁吸工况。支持清单按实测型号公布。[AirPods 通用蓝牙配对](https://support.apple.com/guide/airpods/pair-airpods-with-a-non-apple-device-dev499c9718b/web)
