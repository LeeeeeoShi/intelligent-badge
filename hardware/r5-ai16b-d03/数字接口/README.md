# 数字接口及复位状态复审 · AI16B D03

[逐脚对照](数字接口逐脚.csv)覆盖 19 个位号、207 个逻辑脚，包含空脚和电源。以外盘和本机最终复开图板检查网名，另核影响上下拉和默认态的电阻。未见这组脚表的图板网络差异。下列判断均限于网表、原厂资料及静态模型。硬件放行维持 HOLD。

## 需要优先验证

1. **IMU 唤醒有条件限制。** U6.4 INT1 直达 U1.5 GPIO39，只有两端且无外拉。U6.9 INT2 当前未连接。[Espressif GPIO 指南](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/gpio.html)明确警告 GPIO36、39 中断与 ADC 或无线睡眠组合的限制。不能默认 IMU 在这些条件下可靠中断。需核传感器输出驱动、实际芯片修订和休眠唤醒模式。若必须并发且无法规避，须另版迁移中断后重做布线及验收。GPIO36 仅作 SD_MISO，当前未分配外部中断。GPIO34/35 有 R27/R28 外拉，轮相与独立确认键分开。
2. **扩展口有误动作窗口。** [NXP PCA9554A §6](https://www.nxp.com/docs/en/data-sheet/PCA9554_9554A.pdf#page=7)的复位状态是输入且输出锁存全高。若先把 P3、P6 切成输出，将立即请求电机和背光开启。方向切换前应按目标状态预置锁存并回读，保持 P0–2、P4–5 为输入，P7 复位时序须按屏规。仅重置 ESP32 不会使 U30 同时复位，U30 电源若未充分掉电，输出可能延续热复位前状态。需核主控卡死、主控单独复位和总线被拉低时的电机长转、LED 常亮。若要求这些情景下硬件强制关闭，应另核独立使能措施。
3. **输入态仍有微亮可能。** P6 的内部典型 100 kΩ 上拉与 R35 并联分压支路形成非零电压。以主轨 3.17 V，R35 为 3 kΩ，R33 与 R34 串联为 103.9 kΩ，两支路并联作等效下臂。再取 R34 占比，BL_REF 约 3.371 mV。以 R38 为 1.8 Ω 得理想灯电流约 1.87 mA。P6 主动高时对应约 66.1 mA。P3 仅弱上拉时 Q8 栅压约 92 mV，主动高时约 3.07 V。详见[偏置表](上电偏置.csv)。未计 U8 失调、摆幅、灯串压降及可用余压，不能据此认定实物会亮或完全关闭。待核黑屏、复位和休眠电流。
4. **屏转换器常开。** U26、U27 四路 DIR 各自固定向屏，片选经 R31 上拉，RST 经 R32 上拉，R126–130 定义数据与时钟低态。此结构只支持写向。两颗器件 OE 直接接地，不能依靠软件把输出置于高阻。[TI SN74AVC4T774](https://www.ti.com/lit/ds/symlink/sn74avc4t774.pdf)规定一路电源为地时隔离。若要求整个斜坡高阻，手册建议 OE 上拉并主动控制。现版仍须核 3.17 V、2.5 V、VSYS 起落错序、RST 有效脉宽及屏模块关断时注入。J5 接口第 2、11、12 脚三路供电分离。

## 启动、通信与录放

- [模组绑带表](https://www.espressif.com/sites/default/files/documentation/esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf#page=14)对应 GPIO0 为 BOOT、GPIO2 为功放 DIN、GPIO12 为 BCLK、GPIO15 为 LRCLK、GPIO5 为 LCD_CS。GPIO2 与 GPIO12 应避免外部拉高，尤其关注下载进入及 VDD_SDIO。U28 为接收端，未见在这三条音频线上新增离散强拉。EN 有 R1 与 C1，标称时间常数 10 ms。Q101 和 Q102 交叉控制 EN 与 BOOT，仍须核实际 DTR/RTS 顺序、绑带采样和功放爆音。
- U25 的 1、3、4 通道从桥到主控，通道 2 反向，OE 由 ACT_N 控制。[TI SN74AXC4T774](https://www.ti.com/lit/ds/symlink/sn74axc4t774.pdf)在任一电源低于 100 mV 时隔离。中间电压、外接 J4 供电及推挽冲突需另核。U25.17 未分配电网，封装热盘须按图焊接，勿任意更改网络。
- [QST QMI8658A §1.5 图 6 与下注](https://www.qstcorp.com/upload/pdf/202301/13-52-25%20QMI8658A%20Datasheet%20Rev%20A.pdf#page=10)明确第 11 脚默认输出宜悬空。第 12 页表内的固定电平描述须结合应用图阅读。当前 U6.10 高、.11 空、.12 高、.1 低，接口与 I²C 地址 0x6B 一致。U30 地址脚全低，对应 0x38。U31 沿用 0x36，仍须核对 [MAX17048](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf) 电池侧供电和主轨掉电的锁线风险。R25/R26 各 4.7 kΩ，100 pF 假设下约 398 ns，未计配套板和附加上拉。SD1 的 CMD、CS、MISO、DAT1、DAT2 各有 10 kΩ 上拉，时钟另核实卡边沿和复位静态。
- [ESP32 I²S 能力表](https://docs.espressif.com/projects/esp-idf/en/v5.0/esp32/api-reference/peripherals/i2s.html)允许按 I²S0 录 PDM、I²S1 播标准音频评估。显示应走独立 SPI 主机，另核 DMA 和并发负载。U29 选择脚接地，核单麦有效边沿和 [Knowles 系列时钟](https://www.knowles.com/docs/default-source/default-document-library/sph0655lm4h-1_cornell_ii_datasheet9e1e1c731dff6ddbb37cff0000940c19.pdf#page=5)及完整后缀。U28 的 R99 为 47 kΩ，[MAX98357A](https://www.analog.com/media/en/technical-documentation/data-sheets/max98357a-max98357b.pdf)按选左评估，单声道双时隙复制。J6 两输出均不可接地，J7 为电机，二者线束须防混插。

## 重算方法

运行 `python3 check.py D01目录 空输出目录`。仅需 Python 3.9 以上标准库。脚本核静态网络与元件属性，输出两份 CSV。本文的手册判读和动态风险需独立审核。
