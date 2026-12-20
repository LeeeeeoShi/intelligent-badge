# 硬件选型与结构

用开发板、成品屏和六轴 IMU 验证显示、姿态动效和手机传素材，再接音频验证 Pro。Lite 和 Pro 共用一版 PCB、安装孔、侧键位置和电池舱，以约 58 mm 外径做试装。Ultra 默认从验收合格的 Pro 板开始定制。

圆屏、触控、耳机和性能验收见[大屏选型](display-and-audio.md)。当前台架电气、外壳和采购文件见 [Rev C 工程样机](../hardware/rev-c/README.md)。

## 主控、屏幕和供电

| 部件 | 共用方案 | 按型号装配 |
| --- | --- | --- |
| 主控 | 首轮台架用 ESP32-S3 验证 QSPI 显示、Wi-Fi 和手机 BLE。定制板在 S3 加装经典蓝牙与 ESP32-S31 单模组之间比价和测试 | Pro 和 Ultra 必须能做 A2DP Source。S3 台架加 ESP32-WROOM-32E-N4，Lite 可省装。测试后确定共板主控、Flash 与 PSRAM |
| 显示 | 2.1–2.2 英寸 QSPI 圆屏。量产按可采购实物与最宽可见边框验收锁定 | Lite 非触控 LCD，Pro 电容触控优先询 2.2 英寸 480 × 480 AMOLED。屏座和电源各自评估 |
| 背光 | PWM 调光，闲置关背光并进入休眠 | 按前盖透光率和实测耗电分别标定 |
| 电池 | 单节带保护锂聚合物，按约 500 mAh 候选电芯预留机械空间 | 优先用同一电芯，实测媒体与特效、Wi-Fi 上传和 Pro 语音的耗电 |
| 电源 | 底座经触点给吧唧提供 5 V，以 BQ24073 充电电源路径与 TPS63802 3.3 V 稳压作候选，ADC 和分压采集电池电压 | 用亮屏、Wi-Fi 和耳机直连的并发负载重测峰值压降、休眠漏电和温升，再确认稳压件 |

并排验证两档屏的亮度、色偏、可视区、盖板、模组外廓和尾排空间。画板前向供应商确认 FPC、背光电流、逻辑电平、稳定 QSPI 时钟与上电初始化参数。

桌面验证使用 QSPI 四线数据加 CLK、CS，另接复位、背光和样品可用的 TE。Pro 的触控控制器使用 I²C，接中断及按控制器需要接复位。侧键和 IMU 中断按低功耗状态验证唤醒。

按电芯数据表设充电电流和温控，验证保护板、充电和电源路径。电池、连接器与屏幕排线实际试装后再下板。样板先用台架电源验证，再接电池记录插拔 USB、欠压和充电发热。[ESP32-S3 模组选型](https://products.espressif.com/product-selector)、[圆屏接口与样品](display-and-audio.md#圆屏采购)、[TI BQ24073](https://www.ti.com/product/BQ24073)、[TI TPS63802](https://www.ti.com/product/TPS63802)。

## 传感器和输入

| 量产装配项 | Lite | Pro |
| --- | --- | --- |
| 主键、基础 LCD 接口、供电 | 装 | 装 |
| LSM6DS3TR-C 六轴 IMU，I²C + 中断 | 装 | 装 |
| 电容触控及控制器 | 留空 | 装 |
| PDM 数字麦克风（候选 IM69D127）、录音灯 | 留空 | 装 |
| MAX98357A 功放、扬声器插座和扬声器 | 留空 | 装 |
| 独立静音键 | 留空 | 装 |

六轴 IMU 同时测三轴加速度和三轴角速度。装配时记录 IMU 坐标到屏幕坐标的映射，至少做正立、左右转 90°、倒立和平放验证。熄屏时可关陀螺仪和特效，佩戴模式用低功耗加速度中断唤醒并做阈值和驻留去抖。[ST LSM6DS3TR-C 规格](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf)。

PDM 麦克风优先用 I²S0 接收并转换为 PCM，功放用另一条标准 I²S 输出。Pro 和 Ultra 共用带声孔的壳件，麦克风开孔加密封，扬声器留独立小腔体。Lite 可用无孔后盖或封片。[ESP32-S3 I²S 参考](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html)。

音频器件资料见 [Infineon IM69D127](https://www.infineon.com/part/IM69D127)、[Analog Devices MAX98357A](https://www.analog.com/en/products/MAX98357A.html)。

## PCB 和外壳

- **PCB**。优先四层板保留连续地参考，用 KiCad 或嘉立创 EDA 画板。先放显示 FPC、触控、侧键、电池插座、六触点、天线和六轴 IMU。触控与音频焊位按档位装配，用同一裸板验证 Lite 留空后正常启动。
- **打板与贴装**。同一套 Gerber 出裸板，为 Lite 和 Pro 分别导出 BOM 与贴片坐标。在烧录时写入对应硬件配置，并测试已装部件。Ultra 普通定制从完成检验的 Pro 板装配。
- **前圈**。按实际可采购的屏定轮廓。Lite 使用透明保护片，Pro 采用触控盖板。隐藏卡扣并确认防反光、画面完整和 Pro 触摸灵敏度。
- **后盖**。用 PETG 或尼龙验证卡扣、螺柱和挂绳孔，外侧预留可更换磁吸件和背夹。磁吸只用于固定，六触点继续充电。电池用绝缘托位固定，避开尖锐件、螺钉和排线。
- **Ultra 专项**。定制盖板、更大屏或振动按订单验证接口、空间和功耗。CNC 外圈另做射频与佩戴验证，靠天线一侧保留非金属区。[Espressif PCB 与天线设计指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)。

以通电后从有效画面至壳边的最宽处量边框，目标 ≤3 mm。2.1 英寸候选有效区约 Ø52.92 mm，排线侧非显示区偏长，当前用大屏模型验证装配。量产先选更短下巴的 LCD 或更大有效区的同级圆屏。外形变化时重新检查 PCB、天线、触点和底座。

续航用实测电流按状态加权。举例，500 mAh 电池按可用容量 80%、亮屏 85 mA、休眠 0.5 mA、亮屏占比 20% 计算，平均 17.4 mA，约 23 小时。连续亮屏按同一假设约 4.7 小时。以上电流为演算输入，拿到样板后用实测值替换。
