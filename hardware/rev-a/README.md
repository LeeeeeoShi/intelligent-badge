# 智能吧唧 Rev A

用 KiCad 打开 `intelligent-badge-rev-a.kicad_pro`。原理图、PCB、符号库和封装库随工程提供。板框为约 50 mm 宽、43.2 mm 高的圆形截边草案，按约 58 mm 外壳预留空间。四层板，`In1.Cu` 保留接地覆铜。板顶截边为 ESP32 天线留空间，底部截边对齐 USB-C。

## 装配版本

- **Lite**。保留 U1 ESP32-S3-WROOM-1-N16R8、U2 LSM6DS3TR-C、J1 圆屏接口、USB-C、单节锂电充电和稳压、主键与调试接口。
- **Pro**。在 Lite 的基础上装 MIC1、U6、J5、SW2、D1、C13–C15 和 R22–R24，分别实现麦克风、功放、喇叭、静音键和录音指示。
- **Ultra**。沿用 Pro 板。更大的屏、触摸、外壳和振动按项目另核接口和尺寸。

## 首板电气与结构复核

- 主电源以约 3.18 V 为初值，共供 ESP32-S3 和参考裸屏，给屏的 3.3 V 上限留容差。测量空载、USB 插拔、低电和 Wi-Fi 加音频负载的最低与最高电压。背光电流按裸屏实测。
- BQ24073 的 USB 默认输入限流为 100 mA。按选定电池核对充电电流、NTC 曲线、插头脚位与低电行为，Wi-Fi 和放音负荷由电池辅助供电。
- 核对 FPC 的 15 针方向、外壳内 USB-C 插拔、侧键行程及电池厚度。用实物核对麦克风声孔、钢网开窗和音腔。
- 正式制板前，在 KiCad 重铺铜并跑原生 ERC/DRC，复核 USB 差分走线、开关电源短回路、音频回流、天线净空及供板厂实际叠层。[验证报告](验证报告.md)记录了本次本地检查的范围。

## 参考资料

[ESP32-S3 模组数据手册](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [ESP32-S3 官方封装](https://github.com/espressif/kicad-libraries/blob/main/footprints/Espressif.pretty/ESP32-S3-WROOM-1.kicad_mod) · [LSM6DS3TR-C](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf) · [圆屏 FPC](https://www.buydisplay.com/download/manual/ER-TFT1.28-3_Datasheet.pdf) · [BQ24073](https://www.ti.com/product/BQ24073) · [TPS63802](https://www.ti.com/product/TPS63802) · [IM69D127](https://www.infineon.com/assets/row/public/documents/30/49/infineon-im69d127-datasheet-en.pdf) · [MAX98357A](https://www.analog.com/en/products/MAX98357A.html)
