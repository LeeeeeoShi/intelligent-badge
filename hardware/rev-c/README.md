# 智能吧唧 Rev C 大屏工程样机

Rev C 面向大圆屏窄边框。Lite 做图片、短视频、时钟和 IMU 动效。Pro 在这些功能上加触控、AI 角色和本机蓝牙耳机直连。Ultra 采用通过验收的 Pro，按单选外壳、角色和配件。

| 开始工作 | 文件 |
| --- | --- |
| 备样品、比较报价 | [首轮装机采购单](procurement/first-build.md) · [大圆屏拿样清单](procurement/display-sourcing.md) · [大屏采购工作簿](procurement/智能吧唧_RevC_采购BOM.xlsx) · [向供应商询样](procurement/rfq.md) |
| 试装外壳 | [STEP、STL 与打印说明](mechanical/README.md) |
| 装配 Lite P0 | [KiCad 主板、装配清单和电源](electrical/lite-mainboard/README.md) · [首样验收](p0-test.md) |
| 给立信 Lite 屏接开发板 | [实际针脚和电压](electrical/interface.md) · [台架转接板 KiCad](electrical/lite-adapter/badge-lite-16p-lab.kicad_pcb) · [原理图](electrical/lite-adapter/badge-lite-16p-lab.kicad_sch) |
| 烧录 Lite 样机 | [按键、动效和 Wi-Fi 传图固件](../../firmware/lite/README.md) |
| 验证显示和耳机 | [两套台架和验收记录](bench/README.md) |
| 打开 Pro 手机交互原型 | [模式、角色动作与对话](../../companion/pro-lab/README.md) |
| 做手机端联调 | [Android 与 iOS](../../companion/README.md) · [扫码上手页](../../companion/web/README.md) |
| 复核交付状态 | [Rev C 本地验证记录](verification.md) |

## 首轮装机与验证

1. 已核对立信 Lite 16 针模块的针脚、外廓和背光数据。台架转接板完成 16 针直连布线，几何脚本检查最小异网间距 0.20 mm。实际触点面、KiCad 原生 DRC、铜层填充与实板点亮待确认；这是台架板源件。
2. 当前 2.1 英寸 LCD 的排线侧外廓使原结构达不到整机 ≤3 mm。Pro／Ultra 先询 2.2 英寸 `TOH022XRT-01C`；按 Ø60.30 mm 新量规，同心名义边框 2.802 mm，盖板、尾排与偏心等实样验证。Lite 继续询非触控短下巴 LCD。底座对接保持六触点与防呆键位置，实物压程待测。
3. Pro 触控先用国内有商品页及官方驱动的微雪 28169。耳机先用 S3 + 32E 台架，新联调固件走 I²S PCM 到 A2DP Source。2.2 英寸 AMOLED 窄边前框按公开玻璃尺寸推进试装。台架目标为画面 ≥30 fps、触控 P95 ≤80 ms、手机蓝牙关闭时耳机仍从吧唧接收音频。

Lite P0 主板和装配壳可用于首样工程审查。底座沿用现有独立 5 V、流光、受控触点充电和内部维护数据开关。量产对接由屏、触控 FPC、电池、射频和样件的实测结果决定。
