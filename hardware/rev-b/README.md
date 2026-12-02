# 智能吧唧六触点流光底座

这是 Rev C 大屏版复用的底座参考。底座 PCB 为 68 × 48 mm、四层、板厚 1.0 mm，内层 L2 为接地层。底座外壳约 76 × 86 mm。新吧唧背面以 [Rev C 后壳试装件](../rev-c/mechanical/04-dock-compatible-rear-fit.stl)对应同一触点和防呆键。与 [Rev C Lite P0 主板](../rev-c/electrical/lite-mainboard/README.md)共用六针和机械基准。对 P0 机身，充电器典型总输入为 334 mA，装上后按[首样验收](../rev-c/p0-test.md)复核。

[底座 KiCad](dock/intelligent-badge-dock-rev-b.kicad_pcb) · [底座 Gerber](intelligent-badge-dock-rev-b-gerber.zip) · [灯带控制源码](dock-firmware/src/main.c)

## 使用与维护

- 日常放入带防反向卡键的底座，底座检测到吧唧后开启 5 V 触点。Rev C Lite P0 由 BQ24073 独立管理电池，亮屏及 Wi-Fi 负载会挤占充电电流。灯带由底座的独立 5 V 输入供电。
- 维护时拆开外壳并露出主板正面，断电短接 JP1 和 JP2。重新定位吧唧后，给底座供电，用数据线把底座的 PC DATA 口接电脑。需要强制进下载模式时，通过主板内部 J4 的 BOOT、EN 和 GND 进入 ESP32-S3 ROM 下载模式。完成后断电去掉短接，并测量 JP1、JP2 两对焊盘均恢复开路。
- 主板上无面向用户的 USB 座。JP1、JP2 出厂处于开路，底座外露两根数据触点与 ESP32-S3 双线隔离。J4 是内部调试焊盘，用户素材传输继续走手机无线链路。
- 底座 PC DATA 的 USB-C 不给灯带或吧唧充电。电脑的 5 V 只给 3.3 V LDO 和与数据串联的 TS3USB221A 供电，底座独立 5 V 与 PC 的 5 V 无直流连接，共用信号地。拔 PC 后 USB 开关断开。日常只接底座的 5 V 电源，维护同时接两根线。

## 六触点

按底座 PCB 的正面图，从左到右读 1～6。把吧唧翻到背面单独面对自己时，左右顺序相反。两块板在装配 CAD 前视投影中逐位重合。

| 脚位 | 信号 | 接线 |
| --- | --- | --- |
| 1 | GND | 首选地回流 |
| 2 | DOCK 5V | TPS2552 输出，地触点分隔电源与 USB |
| 3 | GND | USB 数据回流 |
| 4 | D− | USB 2.0 Full-Speed，主板经内部 JP1 |
| 5 | D+ | USB 2.0 Full-Speed，主板经内部 JP2 |
| 6 | DETECT | 吧唧接地，底座上拉。触点接地后使能 TPS2552 |

触点间距 3.00 mm。底座用 6 个 Same Sky CPG-05-TH-B 或经实样确认同外形的弹簧针，按原厂 Ø1.20 mm 孔、Ø2.70 mm 焊盘。吧唧背面是 Ø1.85 mm 平触点，无锡膏。试样可用 ENIG，进行反复吸合磨损试验后再选量产触点表面处理。以 6.30 mm 为弹簧针工作高度，竖向硬限位和压程用实物校准。

TPS2552 使用 49.9 kΩ 限流电阻，典型限流 520 mA。底座有反极性 P 沟道 MOSFET 和 1.1 A 保持电流 PTC。充电与主机数据的首板测试见下方。

## 贴装

- 底座有锡膏的贴片焊盘全部在正面。先用正面钢网在加热台回流，冷却后再手焊直插件。底座 USB-C 的信号脚属于正面回流，四个外壳槽脚用于手焊加固。
- 底座的弹簧针、LED 接口、供电接口、UPDI 排针和电解电容用手焊。新主板的背面平触点与内部数据桥不使用锡膏，按 Rev C 电气接口定版。
- 电池按已确认的 1S 带保护、10 kΩ NTC 线束接法。首次装配核对电池极性和 FPC 触点方向。Pro 麦克风的接地声孔已并入金属化钻孔，一定核对回流时无锡堵、成品孔径和外壳声道。

## 灯带及结构

- 底座 J3 从 pin 1 到 pin 3 为 5V、DIN、GND。接 8 像素 5 V WS2812B GRB 灯条或同协议软灯板，沿底座下缘布置，向半透明 PETG 导光圈出光。DIN 从 J3 走短线到第一颗灯。固件上电运行彩色流动，限亮数值为 48/255。
- ATtiny1614-SNR 灯控通过内置 J5 的 VREF、UPDI、GND 接 5 V 兼容编程器。附源码、编译后的 .hex。用于生成 2.5 MHz 灯带波形的 MCU 工厂时钟保持 20 MHz。
- 供电入口用极性键控 5 V DC 接头，配稳压 5 V／2 A 电源。USB-C 的用途标在底座 PCB 上。输入座、灯条和编程排针的实际外壳位置可通过短线调整。
- STL 是可打印的结构验证件。底座由下壳、半透明光圈、上座组成。键槽要配合新版背盖定位舌。磁铁在上座，吧唧背盖配钢片。实际装配需确认螺钉、磁铁拉力、触点压程和屏幕、电池及无线性能。

## 首板验证

1. 限流上电前测量两个 5 V 输入互不导通，校验端子极性与 JP1、JP2 开路。底座空载和反放时确认无 5 V 触点输出。用限流电源测试检测脚开路、正确入位、拔离和短路保护。
2. 先测试充电和温控，然后在 Wi-Fi 亮屏负载下确认输入压降、充电时间和温升。用冷启动、空电池、拔插和灯带满亮逐项观察。
3. 保持跳线开路确认电脑看不到维护设备。合上两处内部跳线后，用实物记录 USB 识别成功率、连续烧录、重复吸合时的数据稳定性。USB 全速通道仍需实测眼图或误码，底座/主板均未做物理阻抗签核。
4. 打印背盖配合样片，核对接触同心度、正反防呆、针脚伸出和压程。六针合计最大工作弹力约 2.65 N，以装好的外壳实测保持力留余量。
5. 检查灯带 DIN 方向、亮度、扩散效果、底座供电端热插拔、磁铁位置附近的天线效率，以及 Pro 的麦克风声孔和扬声器音腔。

参考资料：[Same Sky 弹簧针](https://www.sameskydevices.com/product/resource/cpg-05-th-b.pdf) · [TI TPS2552](https://www.ti.com/lit/ds/symlink/tps2552.pdf) · [TI USB 开关](https://www.ti.com/lit/ds/symlink/ts3usb221a.pdf) · [ESP32-S3 USB 设计](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) · [Microchip ATtiny1614](https://www.microchip.com/en-us/product/attiny1614)
