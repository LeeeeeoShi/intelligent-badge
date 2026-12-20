# Rev C 大屏硬件物料

[采购工作簿](../hardware/rev-c/procurement/智能吧唧_RevC_采购BOM.xlsx)记录 Lite、Pro 和底座的装配用量、首轮样品数、报价、交期和备选。按[询价稿](../hardware/rev-c/procurement/rfq.md)获取立信 16P 非触控、Tailor Pixels 2.2 英寸 On-Cell AMOLED 和两种蓝牙音频架构的实物参数。

Lite 台架使用 ESP32-S3、立信 2.1 英寸 QSPI 非触控和六轴 IMU。Pro 首轮在 S3 台架加 ESP32-WROOM-32E-N4 做 A2DP Source，同时询 ESP32-S31 评估单模组共板。Pro 和 Ultra 保留内置麦克风、独立静音键、录音指示、小功放和扬声器。

FPC 电源、针号以及六触点底座连接规则以 [Rev C 电气接口](../hardware/rev-c/electrical/interface.md)为准。屏边、尾排、触控配置和整机峰值电流用实物确认。量产尽量共用主板和底座，Lite 省装触控与音频，并使用自己的贴装表和锡膏工艺。
