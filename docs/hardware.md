# 硬件选型与结构

用开发板与成品屏模组点亮 Lite，再换成裸屏加自研小板。结构以约 58 mm 外径做试装，先验证开窗、排线、电池和天线空间。

## 主控、屏幕和供电

| 部件 | Lite 样机建议 | Pro / Ultra 的变化 |
| --- | --- | --- |
| 主控 | ESP32-S3-DevKitC-1-N8R8 点亮。定制板候选 ESP32-S3-WROOM-1-N8R8，8 MB Flash、8 MB PSRAM | 有较大素材或双分区 OTA 需求时评估 N16R8，沿用同一固件工程 |
| 显示 | 1.28 英寸 GC9A01，240 × 240，4 线 SPI。参考模组显示区约 Φ32.4 mm | Pro 用同分辨率带 CST816S 的触摸版。Ultra 评估 1.46 英寸 412 × 412 的 SPD2010 模组，显示 QSPI、触摸 I²C |
| 背光 | PWM 调光，闲置关背光并进入休眠 | 亮度曲线走相同接口，按屏幕和功耗分别标定 |
| 电池 | 单节带保护锂聚合物，以 400–500 mAh 为机械占位 | Pro 评估 500–650 mAh，Ultra 依厚度与重量评估 600–800 mAh |
| 电源 | USB-C 5 V 输入，BQ24074 作带电源路径的充电候选，系统侧评估 3.3 V 升降压稳压，用 ADC 和分压采集电池电压 | 验证同时亮屏、开无线和播放时的电源压降，按峰值电流选择稳压与去耦 |

0.71 英寸 160 × 160 圆屏可作小屏对照。供应商标称尺寸、可视区、模组外形和排线弯折空间分别记录。首版可准备一个带转接板的屏幕和一片同驱动裸屏。画板前从裸屏供应商确认排线间距、针脚、背光电流、逻辑电平与上电初始化参数。

桌面试接时，屏幕与开发板共地。按模组资料接供电，以及 SPI 的 SCLK、MOSI、CS、DC、复位和背光控制。侧键接支持所选休眠模式唤醒的 GPIO，串口打印上电、按键和唤醒事件。

按电芯数据表设充电电流和温控，验证保护板、充电和电源路径。电池、连接器与屏幕排线实际试装后再下板。样板先用台架电源验证，再接电池记录插拔 USB、欠压和充电发热。[ESP32-S3 开发板](https://documentation.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/index.html)、[1.28 英寸屏](https://www.waveshare.com/wiki/1.28inch_LCD_Module)、[1.28 英寸触摸屏](https://www.waveshare.com/wiki/1.28inch_Touch_LCD)、[1.46 英寸屏](https://www.waveshare.com/1.46inch-touch-lcd-module.htm)、[TI BQ24074](https://www.ti.com/product/BQ24074)。

## 传感器和输入

| 器件或输入 | 用途 | 装配建议 |
| --- | --- | --- |
| 侧面轻触按键，GPIO | Lite 的短按、长按、唤醒 | 每档保留，装壳后检查行程和误触 |
| LIS2DW12 三轴加速度计，I²C + 中断 | Pro 识别双敲、抬起或姿态，低功耗唤醒 | Lite 样板预留总线和中断测试点。装壳后按佩戴和桌放两种场景调阈值 |
| CST816S 触控控制器，I²C | Pro 的点按或滑动 | Lite 用侧键验证相同交互。Pro 试样核对盖板与触控灵敏度 |
| 数字 MEMS 麦克风，候选 IM69D127，PDM | Pro 的按住说话 | 留独立麦克风孔和声学密封，录音时点亮指示灯 |
| 小型扬声器和 MAX98357A，I²S | Pro 的语音播放 | 先验证半双工录放。隔开扬声器与麦克风开孔，给功放留峰值电流余量 |
| 环境光传感器 | Ultra 可选，用于自动调光 | 先实测手动亮度与续航，外壳能留采光孔再决定 |

器件资料见 [ST LIS2DW12](https://www.st.com/en/mems-and-sensors/lis2dw12.html)、[Infineon IM69D127](https://www.infineon.com/part/IM69D127)、[Analog Devices MAX98357A](https://www.analog.com/en/products/MAX98357A.html)。

## PCB 和外壳

- **PCB**。优先四层板保留连续地参考，用 KiCad 或嘉立创 EDA 画板。先放显示 FPC、侧键、USB-C、电池插座和天线，留出 5 V、3.3 V、电池、地、串口和下载测试点。
- **前圈**。用黑色 PETG 或打印树脂验证遮边轮廓，小批可询 PC/ABS 方案。透明 PC 前盖先检查反光、划痕和触控灵敏度，圆屏由软垫和止口定位。
- **后盖**。用 PETG 或尼龙验证卡扣、螺柱和挂绳孔，外侧预留可拆背夹或磁吸位。电池用绝缘托位固定，避开尖锐件、螺钉和排线。
- **Ultra 外圈**。评估 CNC 铝合金阳极外圈配塑料后盖，在天线一侧保留非金属区。做塑料壳和金属壳对比，测 Wi-Fi、BLE、装配与佩戴体验。[Espressif PCB 与天线设计指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)。

杨浦 NICE 申请版第 14 页的结构示意可用于参考前盖、圆屏、边框、电路板和背盖的叠层。Lite 的 1.28 英寸参考模组有效直径约 32.4 mm，按 58 mm 圆形正面计算约占正面的 31%。试装时分别记录有效画面和可见黑边，并对比熄屏时前盖能否把屏幕和边框的过渡做自然。

续航用实测电流按状态加权。举例，500 mAh 电池按可用容量 80%、亮屏 85 mA、休眠 0.5 mA、亮屏占比 20% 计算，平均 17.4 mA，约 23 小时。连续亮屏按同一假设约 4.7 小时。以上电流为演算输入，拿到样板后用实测值替换。
