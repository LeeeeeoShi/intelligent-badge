# Rev C Lite P0 主板

工程样板使用立信 LS021I02-QS-V1 2.1 英寸非触控圆屏。 [KiCad 工程](intelligent-badge-lite-rev-c.kicad_pro) · [原理图](intelligent-badge-lite-rev-c.kicad_sch) · [四层 PCB](intelligent-badge-lite-rev-c.kicad_pcb) · [装配清单](assembly.csv) · [几何审查](geometry-audit.json) · [P0 Gerber 与钻孔](intelligent-badge-lite-rev-c-p0-gerber.zip)

## 电路和装配

| 回路 | P0 做法 |
| --- | --- |
| 主控 | ESP32-S3-WROOM-1-N16R8。已有 Lite QSPI、I²C 和按键引脚保持兼容。屏 TE 接 TP1 用于示波器观察。 |
| 电池和电源 | BQ24073RGTR，单节 4.20 V 锂电，线束依次为 BAT+、GND、10 kΩ NTC。底座供电时电池充电设定典型 201 mA，主板总输入限流典型 334 mA。50% 电芯分压接 GPIO1；固件尚未显示电量。 |
| 3.18 V 稳压 | TPS63802DLAR、0.47 µH 电感、反馈 499 kΩ／93.1 kΩ。两颗 47 µF 并联在输出，按实装电容额定偏压检查合计有效值 ≥22 µF。P0 PCB 内层 L2 预留连续 GND。 |
| 屏逻辑 | TLV75528PDBVR 产生 2.8 V VCC，屏 IOVCC 与 ESP32 共用 3.18 V。使用已核对的 16 针接口和对应 FPC 接触面。 |
| LED 背光 | VSYS 供 LEDA，TLV9001 和 AO3400A 控制 LEDK 电流。以 GPIO18 的高电平经 15 kΩ／1 kΩ 以及 2.49 Ω 感测得到约 80 mA；低电平关断。低电量时随可用压差掉亮度。先用假负载测目标和稳定性。 |
| IMU | LSM6DS3TR-C，本机 I²C 4.7 kΩ 上拉，闲置辅助口 SDx、SCx 接地，六轴朝向按实装校准。 |
| 底座与数据 | 机身背面六个 Ø1.85 mm 接点，P1–P6 为 GND、5 V、GND、D−、D+、DETECT。JP1、JP2 默认断开。设备开盖后才可短接做维护。 |
| 贴装 | 锡膏都在正面。侧键和调试接口是内部手焊焊盘，电池接口为手焊通孔。主板外露面走底座接点。 |

[立信 16 针屏](https://pdf.lessonsd.com/download.php?id=56) · [BQ24073](https://www.ti.com/lit/ds/symlink/bq24073.pdf) · [TPS63802](https://www.ti.com/lit/ds/symlink/tps63802.pdf) · [TLV755P](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) · [TLV9001](https://www.ti.com/lit/ds/symlink/tlv9001.pdf) · [LSM6DS3TR-C](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf)

## 尺寸和现有底座

- PCB 1.0 mm，圆弧外廓的基准直径 Ø52.8 mm，右侧直边给无线模组天线让位。安装孔 H1、H2 与 P0 后壳定位针对应。
- 六触点间距 3.00 mm，定位于圆心下方 +20.50 mm。使用 Rev B 已有 68 × 48 mm 底座板、灯带和电源保护。两块板按装配坐标校核接点。 [底座设计和已有 Gerber](../../../rev-b/README.md)
- [P0 面壳和后壳](../../mechanical/README.md)包络 Ø62 mm。现用屏和该壳体的最大投影边框为 4.84 mm。3 mm 是量产目标，后续用更短下巴的屏和实际公差重做。

## 开板前检查

已经用 KiCad 10.0.8 填充内层地，DRC、ERC、未连通和图板差异检查均为零。原生导出十个 Gerber 层、PTH／NPTH 钻孔和作业文件，附[电气规则报告](native-erc.json)和[布线规则报告](native-drc.json)。P0 用于工程打样。下板前按实际采购件复核焊盘与 FPC 接触面、电源反馈和 USB 回流，拿到板后再逐轨限流上电。

第一轮使用[验收记录](../../p0-test.md)。先确认 PCB 电源和屏初始化，再接电芯、壳体和底座。

可用 `source/generate.py --session source/p0-candidate.ses` 重建 KiCad 文件，再用 `source/audit.py source/p0-candidate.ses` 复核几何。Python 依赖见 [源文件依赖](source/requirements.txt)。
