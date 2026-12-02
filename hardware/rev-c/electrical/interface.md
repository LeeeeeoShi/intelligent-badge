# Rev C 电气接口与原理图输入

下列数字是立信 16P 样屏和开发板的连线定义。用于限流台架。Pro 量产连接器必须按实际出货图另填，不能复用 16P 定义，也不能从暂定的 40P 图猜触控和接口选脚。

## Lite QSPI 台架

| Lite FPC | 定义 | ESP32-S3 DevKitC-1 ／台架 |
| ---: | --- | --- |
| 1 | LEDK | 独立限流背光源负端 |
| 2 | LEDA | 独立限流背光源正端 |
| 3 | GND | 公共 GND |
| 4 | CS | GPIO10 |
| 5 | SCL | GPIO12 |
| 6 | RESET | GPIO16 |
| 7 | IO3 | GPIO15 |
| 8 | IO2 | GPIO14 |
| 9 | IO1 | GPIO13 |
| 10 | IO0 | GPIO11 |
| 11 | TE | GPIO17，首轮只观察，不接到显示写逻辑 |
| 12 | VCC | 样屏独立逻辑电源，典型 2.8 V |
| 13 | IOVCC | 和主机信号匹配的接口电源 |
| 14–16 | GND | 公共 GND |

立信原 PDF 第 4、7 页一致，Pin 13 为 IOVCC、Pin 14 为 GND。Pin 1 和 FPC 接触面要拿样确认。初测可用经实测始终不超 3.30 V 的 IOVCC 和主机信号电源，先检查上电过冲。也可将屏端设为 2.8 V 并加验证过的快速推挽双向电平转换，IO0 至 IO3 双向，TE 从屏到主机。VCC 单独 2.8 V 限流，地共用。启停时先保持 CS 和 RESET 在已确认状态，屏电源存在时才驱动信号，禁止通过数据线反向供电。LED 为四颗并联的灯，独立限流，逐步提高至数据表的典型总电流 80 mA，勿把 LEDA 直接接电源或 GPIO。[立信原 PDF](https://pdf.lessonsd.com/download.php?id=56) · [DevKitC-1 引脚](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html)

GPIO4／5 留给六轴 IMU 的 I²C，GPIO6 留给 IMU 中断，GPIO7 留给按键。先用短连接和较低写时钟确认颜色、复位和相序，再以短回流路径的转接板验证吞吐。规格书读最小周期和写最小周期不同，台架只做连续写屏。供应商确认初始化表后再冻结驱动表。

[Lite 台架转接板](lite-adapter/badge-lite-16p-lab.kicad_pcb)把 16 针转到手焊排针。用 FPC 实物确认触点方向后，在 KiCad 填充 B.Cu 地并跑 DRC，再导出转接板 Gerber。几何脚本和独立解析已确认 16 路映射和最小 0.20 mm 异网间距。

## Pro 两套可比较接法

| 连接 | S3 + 32E 台架 | S31 单模组 |
| --- | --- | --- |
| 显示、触控、IMU、手机 BLE、Wi-Fi | S3 侧。显示沿用开发台架的 QSPI 逻辑，实际触控 FPC 独立审查 | 同一 S31。用 DeskNob 移植验证时按其 BSP 走，产品板按模组数据表重新分配 |
| A2DP 发射 | 32E，关闭其 Wi-Fi。S3 为 I²S 主机，`BCLK GPIO2`、`WS GPIO21`、`PCM_OUT GPIO18` → 32E `GPIO27`、`GPIO25`、`GPIO26`；共地，32E 从机接收。台架先确认协商的音频采样率与输出匹配 | 内部 A2DP Source，利用音频队列与显示队列分开调度 |
| 发射控制 | S3 `TX GPIO39` → 32E `RX GPIO16`，32E `TX GPIO17` → S3 `RX GPIO40`。仅适用 WROOM-32E 开发板，核对板背标识。UART 规划负责设备发现、选择、重连和静音状态 | 固件内部 API，手机 BLE 传控制命令，无音频回放路由 |
| 音频输入输出 | 内置 PDM 麦克风和 I²S 喇叭功放。耳机模式关闭功放，按键切换且保留扬声器默认静音 | 相同产品功能。S31 引脚分配需避开模组内部连接与启动脚 |
| 电源与 RF | 分别由开发板 USB 供电并共地。量产校核双 2.4 GHz 天线净空和错峰，不并联两块开发板的电源输出 | 校核 Wi-Fi／BLE／经典蓝牙共存峰值，按壳体及磁吸件做最终射频验收 |

## 底座与单面回流

正面回流所有有锡膏的器件。保留独立的 Lite/Pro 锡膏层或选焊钢网。背面只有六个无锡膏的平触点。保留 `GND / 5 V / GND / D− / D+ / DETECT`、3.00 mm 间距和背盖防呆舌。[Rev B 底座接口与测试](../../rev-b/README.md)

底座 5 V 输出继续由检测和限流开关控制，灯带用底座独立电源。日常访问仅 BLE／Wi-Fi。数据两个内部桥默认开路，维护时需拆盖并启用后再通过底座到电脑。S31 主板须重新核对 USB 模式、ESD、走线及恢复出厂策略。底座 5 V、数据口 5 V、单节锂电池和屏背光在首板按原理图逐轨限流验证。桌面例程只用于开发板 USB 电源。

按现有屏和器件已完成 [Lite P0 主板](lite-mainboard/README.md)。P0 的 TE 留测试点、GPIO18 负责打开恒流背光。Pro 的主板在触控 FPC、屏电源、峰值负载和耳机台架验证之后继续定型。
