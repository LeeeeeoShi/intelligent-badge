# Rev C 大圆屏拿样清单

2026-12-01。目标是圆形有效区，Lite 非触控、Pro 电容触控，整机最宽边框 ≤3 mm，动态画面 ≥30 fps。报价表中的候选数量用于询价。未确认出货料号的屏暂留在候选栏。

## 首轮样品与供应商

| 用途 | 型号与配置 | 公开供货信息 | 拿样和短板 |
| --- | --- | --- | --- |
| Pro／Ultra 窄边首轮 | **Tailor Pixels TOH022XRT-01C**。2.2 英寸 AMOLED，480 × 480，亮屏 Ø55.296 mm，玻璃名义 57.396 × 57.796 × 0.748 mm，ICNA3312 和 FT3269 On-Cell 触控。原厂图有 40 针连接器和折弯出货图。 | 原厂裸模组页面公开 **US$16–22**。库存、首样实价、含税价和运费待回复。 | 询 **2 片裸模组**、配套点亮转板、实际 QSPI 电气与时序、RGB565 初始化、供电参考图。量黑边、尾排折弯后最大外廓，以及安装后的触控。 [原厂规格书](https://tailorpixels.com/wp-content/uploads/2026/11/TOH022XRT-01C_2.2-inch-round-touch-amoled-480x480-MIPI-QSPI-SPI.pdf) · [深圳工厂询价入口](https://tailorpixels.com/contact/) |
| Pro 盖板选项 | **TOH022XRT-02CG**。供应商页面列带盖板版本。公开规格书链接实际指向 `01C` 裸模组，里面的盖板外形为空。 | 带盖板页面公开 **US$17–25**。 | 先索取 `02CG` 实际盖板 DXF、黑印开窗和公差。若原盖板或触控叠层超外径，比较 `01C` 加定制盖板的总价。 [带盖板产品页](https://tailorpixels.com/product/2-2-inch-round-touch-amoled-480x480-mipi-qspi-spi/) |
| Lite 低成本对照 | **立信 LS021I02-QS-V1**。2.1 英寸、360 × 360、16 针原生 QSPI、无触控。用现有 Rev C 转接板点亮。 | 原厂有完整规格书，报价、库存和交期待确认。 | 询 **2 片现规格**作台架，同时询实际短排线侧非显示区的模组版本。原版最远点距画面中心约 29.62 mm，整机无法按当前结构做 ≤3 mm。 [立信原图](https://pdf.lessonsd.com/download.php?id=56) · [立信采购联系](https://www.lessonsd.com/news.html?start=341) |
| Lite 同档 LCD 补询 | **HuaXin HX0208Y001** 和 **LMT21023C18**。两家都列 Ø52.92 mm 有效区、360 × 360、原生 QSPI、57.58 mm 长边。 | HuaXin 页面量产起订 1000，页面交期 6–8 周。LMT 按料号询。 | 同尺寸可作为供货比价。当前图纸尺寸不构成窄边改进。问 Lite 不带触控的短下巴实际 SKU、小批可供和现成工装。 [HuaXin 产品页](https://www.lcdtftdisplays.com/sale-55192575-2-08-inch-round-tft-display-module-360x360-dots-qspi-interface-driving-ic-gc9b72.html) · [LMT 规格与询价](https://lmtdisplay.com/lmt21023c18/) |
| Pro 功能台架 | **VIEWE SFG-VIEWE-DesKnob**。ESP32-S31、2.1 英寸 GC9B72NA QSPI、CST826、音频，适合验证耳机与画面并发。 | 厂商公布整机及 QSPI 接口文档，公开现货与价格未核实。微雪 `28169` 有国内官方店页面，可用于触控和渲染开发，使用 RGB，耳机测试另接经典蓝牙模块。 | 向 VIEWE 询一台、所用裸屏独立料号及盖板外廓。VIEWE 的 40 针接口与雅克斯的 40 针引脚定义不同。 [VIEWE 原厂指南](https://github.com/VIEWESMART/VIEWE-DesKnob#display-interface-fpc1-core-board-qspi-wiring) · [微雪官方店](https://ic-item.jd.com/10113984165728.html) · [微雪 RGB 规格](https://www.waveshare.com/esp32-s3-touch-lcd-2.1.htm?sku=28169) |

Lite 仍沿用非触控要求。首选让 LCD 厂按画面中心提供可报价的短下巴图，另询 Tailor Pixels 有没有实物可供的同外边界、去掉触控的变体。两种屏路线的总价要含屏、盖板、连接器、驱动电源和装配。原厂明确给出非触控料号、交期和完整外形后再锁 Lite。

筛选过的同尺寸路线上，BINTU-P-0044 的公开样单是 5 片共 US$250。悦邦同级 OLED 公布的是 MIPI 接口。两者当前不进入首批备料。常见 2.1 英寸 ST7701S 480 × 480 屏的 SPI 用于命令、像素走 RGB，Panox 的长边为 59.71 mm。 [BINTU 公开样价](https://jingzhimei.en.made-in-china.com/product/DQeUrWhOYmfs/China-2-2-Inch-480X480-Round-Amoled-Display-Module-for-Smart-Wall-Switches.html) · [悦邦接口](https://www.yup-tech.com/en/productInfo/10179.html) · [Panox 规格](https://panoxdisplay.com/tft-lcd/2-inch-round-tft-lcd-module.html)

## 2.2 英寸样件设计输入

- **前面开窗。** 先用 Ø60.30 mm 外壳投影和 Ø54.696 mm 开窗作装配评估。开窗比亮屏有效区每边收 0.30 mm，这个留量是本项目的初始取值，最终由遮边和偏心实测确认。同心名义边框为 2.802 mm，外圆和开窗的中心偏差加径向制造误差必须控制在 0.198 mm 内。新 STEP 和 STL 是这一尺寸的视觉规。[2.2 英寸量规](../mechanical/06-amoled-60p3-bezel-gauge.stl)
- **排线和电源。** `01C` 原图显示两处弯折的排线，需用折弯出货件量后方元件凸出、触控转接及接口空间。原图列 `BK13C06-40DP2-0.35V`。规格书列显示 `ELVDD` 典型 +3.5 V、`ELVSS` 典型 −3.2 V，并另有 `VCI`、`IOVDD` 与触控供电。应用电路和初始化仍标待补。先拿官方点亮转板与时序，单独做新的 AMOLED 电源和接口，沿用现有 16 针转接板只验证立信 LCD。 [原厂图纸和电气规格](https://tailorpixels.com/wp-content/uploads/2026/11/TOH022XRT-01C_2.2-inch-round-touch-amoled-480x480-MIPI-QSPI-SPI.pdf#page=5)
- **30 fps 门槛。** 规格书列面板典型 60 Hz。480 × 480 全帧用 RGB565 在 30 fps 时需要 13.824 MB/s，40 MHz 四线 QSPI 的理论带宽为 20 MB/s。三字节像素需要 20.736 MB/s，已超过该时钟的理论值。采购时约定实物支持 RGB565、四数据线、实测稳定写入时钟和 `TE`，台架最后测触控、Wi-Fi 和直连耳机同时运行的实际帧率。 [原厂电性表](https://tailorpixels.com/wp-content/uploads/2026/11/TOH022XRT-01C_2.2-inch-round-touch-amoled-480x480-MIPI-QSPI-SPI.pdf#page=8) · [乐鑫 SPI 主机驱动](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/spi_master.html)
