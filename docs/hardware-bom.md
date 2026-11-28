# 首版硬件物料与接口

Lite 和 Pro 共用同一块约 58 mm 外壳内的主板。首版优先用非触摸圆屏、一颗六轴 IMU、模组内置存储和天线。Pro 在同一块板上加装音频。Ultra 通常用已通过测试的 Pro 板，特殊屏幕、触摸或振动按定制单验证。

## Lite 和 Pro 共用物料

| 部件 | 首版型号或规格 | 单台数量 | 用途和待确认项 |
| --- | --- | ---: | --- |
| 主控 | ESP32-S3-WROOM-1-N16R8 | 1 | 16 MB Flash、8 MB PSRAM，使用模组自带 Wi-Fi 和天线。Flash 存图片、短视频和角色包，PSRAM 用于刷新、解码和音频缓冲 |
| 圆屏 | 1.28 英寸 240 × 240 非触摸 IPS，GC9A01。裸屏样品优先看 EastRising ER-TFT1.28-3 非触摸版 | 1 | 两档用同一块屏。带转接板的 Waveshare 19192 用于桌面点屏；装壳时用确认过机械尺寸的 FPC 裸屏 |
| 姿态传感器 | ST LSM6DS3TR-C | 1 | 一颗芯片含三轴加速度计和三轴陀螺仪。I²C 加一个中断脚，首测按 104 Hz 采样，验证雪花和流光随姿态变化 |
| 锂电池 | 3.7 V 标称、4.2 V 满充的单节带保护锂聚合物，约 400–500 mAh | 1 | 容量按装壳与续航实测定。核对电芯、保护板、线束、插头极性和实际厚度 |
| 充电与供电路径 | TI BQ24073RGTR | 1 | USB 5 V 输入、单节锂电充电与 4.4 V 电源路径输出。保留电池温度检测，按样品电芯数据设输入和充电电流 |
| 系统稳压 | TI TPS63802DLAR，目标 3.3 V | 1 | 电池下降时也能稳压。配电感、反馈电阻和去耦电容，验证 Wi-Fi 与音频峰值下的电源余量 |
| 电池监测 | 与充电器匹配的电芯 NTC，电池电压分压加 ADC | 各 1 组 | NTC 供充电器看电芯温度。ADC 做电量提示和低电提醒，电量档位用实测标定 |
| USB-C 与保护 | USB 2.0 Type-C 母座、CC 下拉、低电容数据线 ESD、VBUS 保护 | 1 组 | 5 V 充电与 USB 烧录。连接器要能和外壳开孔对齐，量产前测 A-to-C 和 C-to-C 两种线 |
| 操作与背光 | 侧按式轻触开关、背光驱动或 MOSFET、PWM | 各 1 组 | 侧键切换素材与唤醒。裸屏 LED 背光按样品电流与 Vf 选驱动，MCU GPIO 负责控制 |
| 装配与调试 | 四层 PCB、屏幕 FPC 座、电池插座、主控复位和 BOOT 电路、测试点 | 1 组 | FPC 座按实物的针数、间距和触点方向选。留 USB、串口、电源和传感器测试点 |
| 外壳 | 透明 PC 前片、黑色前圈、后盖、软垫和固定件 | 1 套 | PETG 首轮试装。检查遮边、排线弯折、背夹、USB 插拔和电芯空间 |

首版用模组的 Flash 存媒体，时钟用手机校时和芯片本地计时。屏幕优先询价同规格的普通 FPC 裸屏，按实际料号锁排线与驱动。ER-TFT1.28-3 的屏逻辑供电上限为 3.3 V，样板须核对系统电源容差和 I/O 电平，再确定屏幕供电方式。[裸屏数据手册](https://www.buydisplay.com/download/manual/ER-TFT1.28-3_Datasheet.pdf)

打样保留 N16R8，方便验证短视频、特效和 Pro 动态角色的峰值内存。Lite 量产可询同系列的 N16R2，保留 16 MB Flash，待 2 MB PSRAM 跑通视频与特效压力测试后再采用。时钟和素材空间先实测，再决定是否增加外部器件。[Espressif 模组规格](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)

## Pro 加贴物料

| 部件 | 首版候选 | 单台数量 | 连接与用途 |
| --- | --- | ---: | --- |
| 数字麦克风 | Infineon IM69D127，PDM | 1 | PDM 时钟和数据接 I²S0，麦克风位置与外壳声孔对齐 |
| 小功放 | Analog Devices MAX98357A | 1 | I²S 单声道播放，首版用 3.3 V 供电。按数据手册布置增益、声道与关断 |
| 扬声器 | 8 Ω、约 1 W 额定的小型单声道喇叭 | 1 | 两端接功放差分输出。样品按厚度、实测响度与外壳腔体选，额定功率用于选件 |
| 录音与静音 | 录音 LED、限流电阻、独立静音键 | 各 1 组 | 录音时显示状态。副键可打断录放，空闲时进入菜单 |
| 声学与接插件 | 麦克风密封圈、出音防尘网、扬声器连接器和软垫 | 1 套 | 隔开麦克风孔与扬声器腔体，先用同壳实测收音和播放 |

Lite 跳过 Pro 音频区的贴装。首版选 LSM6DS3TR-C 和 BQ24073 是为了控制共用件成本，并保留六轴采样、充电温控及电源路径。建议按两份 BOM 和两份贴片坐标询价，实际以采购数量和装配报价为准。[六轴 IMU 参考价](https://www.lcsc.com/product-detail/C967633.html) · [充电芯片参考价](https://www.lcsc.com/product-detail/C15220.html) · [稳压芯片参考价](https://www.lcsc.com/product-detail/C2845237.html)

## 接口与 GPIO 草案

端口分配以 ESP32-S3-WROOM-1-N16R8 为基准，画板前用实际开发板和原理图核对。

| 功能 | 主控端口 | 连接备注 |
| --- | --- | --- |
| LCD | GPIO12 SCLK、GPIO11 MOSI、GPIO10 CS、GPIO9 DC、GPIO8 RST、GPIO13 BL_PWM | 4 线 SPI 显示，背光 PWM 接独立驱动 |
| LSM6DS3TR-C | GPIO4 SDA、GPIO5 SCL、GPIO6 INT1 | I²C 上拉至 3.3 V。装配文件记录 IMU 的 X、Y、Z 轴对应的屏幕方向 |
| 基础控制 | GPIO7 主键、GPIO1 电池电压 ADC | 主键接低电平按下，验证低功耗唤醒。ADC 输入做分压和滤波 |
| 充电状态 | GPIO38 CHG、GPIO48 PGOOD | 仅定制板接入，按充电 IC 开漏输出接上拉。部分开发板的这两个 GPIO 接板载 LED，桌面联调先用充电模块状态灯 |
| Pro 麦克风 | GPIO16 PDM_CLK、GPIO17 PDM_DATA | I²S0 PDM 接收 |
| Pro 扬声器 | GPIO2 BCLK、GPIO21 WS、GPIO18 DOUT、GPIO14 AMP_EN | I²S1 标准输出。功放使能级在 MCU 复位时保持静音 |
| Pro 指示和副键 | GPIO47 录音 LED、GPIO15 静音键 | 副键作为菜单和录放控制入口 |
| USB 与调试 | GPIO19 USB D−、GPIO20 USB D+、GPIO43 TX、GPIO44 RX、GPIO0 BOOT | USB 烧录与串口备份，留 EN 与电源测试点 |

GPIO35–37 留给 N16R8 的八线 PSRAM。GPIO0、3、45、46 按启动配置脚处理。将模组天线布在壳体边缘，避开背夹、磁铁、屏幕排线和电池。[Espressif 模组规格及引脚](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Espressif PCB 布局指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)

## 首轮联调先备这些

1. **Lite 桌面包**。ESP32-S3 DevKitC-1 一块、Waveshare 19192 圆屏一块、LSM6DS3TR-C 转接板一块、侧键与跳线。用 USB 供电，先跑通图片、按键、姿态特效和短视频。
2. **Pro 音频包**。3.3 V 兼容 PDM 麦克风转接板一块、MAX98357A 转接板一块、8 Ω 小喇叭两只候选。先测录放，再测带 Wi-Fi 的语音、静音和低电量工况。
3. **装壳样品**。非触摸裸屏两片、保护电池两块候选和一套打印外壳。按实际 FPC、电池和扬声器确认机械尺寸。屏幕供应商变更时复核裸屏逻辑电平、背光参数及排线针脚。
4. **下板前**。确认充电器 OUT 的稳态和插拔尖峰符合稳压器输入范围。用所选电芯确认充电温控、低压下的亮屏和播放，以及同时亮屏、Wi-Fi 和放音时的压降。具体阻容、电感、连接器封装随原理图和样品定版。

厂商资料见 [Waveshare 桌面屏模组](https://www.waveshare.com/wiki/1.28inch_LCD_Module)、[EastRising 裸屏规格](https://www.buydisplay.com/tft-display/wearable-tft-display/1-28-inch-tft-lcd-display-240x240-round-circle-screen-for-smart-watch)、[ST 六轴 IMU](https://www.st.com/en/mems-and-sensors/lsm6ds3tr-c.html)、[TI 充电芯片](https://www.ti.com/product/BQ24073)、[TI 稳压芯片](https://www.ti.com/product/TPS63802)、[Infineon 麦克风](https://www.infineon.com/part/IM69D127)和 [ADI 功放](https://www.analog.com/en/products/MAX98357A.html)。
