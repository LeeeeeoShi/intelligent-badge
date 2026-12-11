# 智能吧唧 Rev D P3 独立主板

[KiCad 项目](badge-s31-rev-d.kicad_pro) · [原理图](badge-s31-rev-d.kicad_sch) · [PCB](badge-s31-rev-d.kicad_pcb) · [出板前检查](PREFLIGHT.md) · [USB 阻抗](USB-IMPEDANCE.md) · [首板测试清单](FIRST-ARTICLE.md) · [嘉立创下单备注](manufacturing/JLCPCB-ORDER.txt) · [物料表](manufacturing/BOM.csv) · [贴片坐标](manufacturing/CPL-SMT.csv) · [Gerber 评审包](manufacturing/Badge_RevD_P3_Gerber_DFM.zip)

这是一份工程评审版。PCB、原理图、符号库与封装库在本目录可独立打开。生产文件供报价、DFM 和评审。本版锁定嘉立创四层叠层、调整 USB 主差分段并整理了首板测试。

- ESP32-S31-WROOM-1-N16R16V 负责原生 USB、Wi-Fi 和经典蓝牙 A2DP Source。耳机直连硬件为标配，固件需要切换到 S31 并在目标耳机上测首配、音频、自动重连和媒体共存。[乐鑫 A2DP API](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s31/api-reference/bluetooth/esp_a2dp.html)
- 机身 USB-C 与磁吸触点均支持 5 V 充电。两个 USB 数据焊桥出厂均开路。烧录前同时短接机内 JP3 和 JP3，按需在复位时拉低 IO61，完成后清除两处焊锡。J4 依次为 GND、TX、RX、BOOT、EN、3.17 V 参考。
- USB-C 与磁吸各自用 TPS259470ARPWR 实现过压关断、软启动和反接／回灌阻断。两板共用 33 种精确订货料号，合并去重共 45 种。重叠率按交集／并集计算，由 69.2% 提至 73.3%。
- J3 为受保护的 1S 4.20 V 电芯连接。1 BAT+，2 GND，3 NTC。采用 GH 键位插座及合适的 10 kΩ NTC 线束。
- 16 针立信 QSPI 圆屏，2.8 V VCC、3.17 V IOVCC，四并 LED 恒流典型约 79 mA。低电芯压差与满亮并发验证保留在上板计划。

打开本项目请保留本地 `BoardParts.pretty`、`BoardParts.kicad_sym`、`fp-lib-table`、`sym-lib-table`。采用 Espressif 和 KiCad 库几何的部分见 [封装授权](footprint-license.md)。
