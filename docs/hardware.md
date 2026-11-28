# 硬件选型与结构

用开发板、成品屏和六轴 IMU 验证显示、姿态动效和手机传素材，再接音频验证 Pro。Lite 和 Pro 共用一版 PCB、安装孔、侧键位置和电池舱，以约 58 mm 外径做试装。Ultra 默认从验收合格的 Pro 板开始定制。

## 主控、屏幕和供电

| 部件 | 共用方案 | 按型号装配 |
| --- | --- | --- |
| 主控 | 开发阶段可用 ESP32-S3-DevKitC-1-N8R8。定制板优先统一 ESP32-S3-WROOM-1-N16R8，16 MB Flash、8 MB PSRAM | 用同一种主控与 Flash 容量，便于复用固件、OTA 分区与采购 |
| 显示 | 1.28 英寸 GC9A01，240 × 240，4 线 SPI。参考模组显示区约 Φ32.4 mm | 两款量产版共用同一非触摸屏，触摸作为 Ultra 可选项 |
| 背光 | PWM 调光，闲置关背光并进入休眠 | 按前盖透光率和实测耗电分别标定 |
| 电池 | 单节带保护锂聚合物，按约 500 mAh 候选电芯预留机械空间 | 优先用同一电芯，实测媒体与特效、Wi-Fi 上传和 Pro 语音的耗电 |
| 电源 | USB-C 5 V 输入，BQ24074 作电源路径充电候选，系统侧评估 3.3 V 升降压稳压，用 ADC 和分压采集电池电压 | 以亮屏、Wi-Fi、音频、振动的最大允许并发负载留余量。按档验证峰值压降与休眠漏电 |

0.71 英寸 160 × 160 圆屏可作小屏对照。供应商标称尺寸、可视区、模组外形和排线弯折空间分别记录。首版可准备一个带转接板的屏幕和一片同驱动裸屏。画板前从裸屏供应商确认排线间距、针脚、背光电流、逻辑电平与上电初始化参数。

桌面试接时，屏幕与开发板共地。按模组资料接供电，以及 SPI 的 SCLK、MOSI、CS、DC、复位和背光控制。侧键接支持所选休眠模式唤醒的 GPIO，串口打印上电、按键和唤醒事件。

按电芯数据表设充电电流和温控，验证保护板、充电和电源路径。电池、连接器与屏幕排线实际试装后再下板。样板先用台架电源验证，再接电池记录插拔 USB、欠压和充电发热。[ESP32-S3 模组选型](https://products.espressif.com/product-selector)、[1.28 英寸屏](https://www.waveshare.com/wiki/1.28inch_LCD_Module)、[1.28 英寸触摸屏](https://www.waveshare.com/wiki/1.28inch_Touch_LCD)、[TI BQ24074](https://www.ti.com/product/BQ24074)。

## 传感器和输入

| 量产装配项 | Lite | Pro |
| --- | --- | --- |
| 主键、基础 LCD 接口、供电 | 装 | 装 |
| LSM6DSOX 六轴 IMU，I²C + 中断 | 装 | 装 |
| PDM 数字麦克风（候选 IM69D127）、录音灯 | 留空 | 装 |
| MAX98357A 功放、扬声器插座和扬声器 | 留空 | 装 |
| 独立静音键 | 留空 | 装 |

六轴 IMU 同时测三轴加速度和三轴角速度。装配时记录 IMU 坐标到屏幕坐标的映射，至少做正立、左右转 90°、倒立和平放验证。息屏时可关陀螺仪和特效；若后续需要抬起唤醒，再评估低功耗加速度中断。[ST LSM6DSOX 规格](https://www.st.com/en/mems-and-sensors/lsm6dsox.html)、[ST 运行模式说明](https://www.st.com/resource/en/application_note/an5272-lsm6dsox-alwayson-3axis-accelerometer-and-3axis-gyroscope.pdf)。

PDM 麦克风优先用 I²S0 接收并转换为 PCM，功放用另一条标准 I²S 输出。Pro 和 Ultra 共用带声孔的壳件，麦克风开孔加密封，扬声器留独立小腔体。Lite 可用无孔后盖或封片。[ESP32-S3 I²S 参考](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2s.html)。

音频器件资料见 [Infineon IM69D127](https://www.infineon.com/part/IM69D127)、[Analog Devices MAX98357A](https://www.analog.com/en/products/MAX98357A.html)。

## PCB 和外壳

- **PCB**。优先四层板保留连续地参考，用 KiCad 或嘉立创 EDA 画板。先放显示 FPC、侧键、USB-C、电池插座、天线和六轴 IMU。音频相关焊位做成可选，留测试点验证 Lite 在不装音频时正常启动。
- **打板与贴装**。同一套 Gerber 出裸板，为 Lite 和 Pro 分别导出 BOM 与贴片坐标。在烧录时写入对应硬件配置，并测试已装部件。Ultra 普通定制从完成检验的 Pro 板装配。
- **前圈**。用黑色 PETG 或打印树脂验证遮边轮廓，小批可询 PC/ABS 方案。透明 PC 前盖先检查反光、划痕和触控灵敏度，圆屏由软垫和止口定位。
- **后盖**。用 PETG 或尼龙验证卡扣、螺柱和挂绳孔，外侧预留可拆背夹或磁吸位。电池用绝缘托位固定，避开尖锐件、螺钉和排线。
- **Ultra 专项**。触摸、大屏或振动按订单验证接口、空间和功耗。CNC 外圈另做射频与佩戴验证，靠天线一侧保留非金属区。[Espressif PCB 与天线设计指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)。

杨浦 NICE 申请版第 14 页的结构示意可用于参考前盖、圆屏、边框、电路板和背盖的叠层。Lite 的 1.28 英寸参考模组有效直径约 32.4 mm，按 58 mm 圆形正面计算约占正面的 31%。试装时分别记录有效画面和可见黑边，并对比熄屏时前盖能否把屏幕和边框的过渡做自然。

续航用实测电流按状态加权。举例，500 mAh 电池按可用容量 80%、亮屏 85 mA、休眠 0.5 mA、亮屏占比 20% 计算，平均 17.4 mA，约 23 小时。连续亮屏按同一假设约 4.7 小时。以上电流为演算输入，拿到样板后用实测值替换。
