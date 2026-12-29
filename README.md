# 智能吧唧 Pro 2.1 · R42D 右手六针一体板

**2026-12-29 · D03 回流复核未通过，M03 暂停放行。** 主板 `ec69d0e6`，Link51 `313087a1`。禁止按本包投板、开钢网、采购或烧录。

[最新工程与复跑](hardware/r42d-review/README.md) · [复验记录](hardware/r42d-review/复验记录.md) · [回流差异](hardware/r42d-review/审查/D回流差异.csv) · [剩余问题与计划](hardware/r42d-review/下一步.csv) · [坐标核料包](hardware/r42d-review/坐标采购_REVIEW_ONLY.zip) · [上版存档](hardware/r42c-review/README.md)

- SD1 改为 [Amphenol GTFH08131YHR 标准翻盖座](https://www.amphenol-cs.com/product/gtfh08131yhr.html)，移除定制加高件。仅改动 198 个封装中的 SD1，局部重布 23 个网络。右手连续拨轮、长键及六针位置不变。
- 增加独立换卡检修盖，按低频维护换胶。整机模型厚度从 24.21 降到 **21.71 mm**。需实测取放、薄壁和密封。不得沿用 C 版封装、坐标或物料表。
- 两板 ERC、三态 DRC、未连接和图板差异均为零。历史 58 路供电复算通过。D03 与上版同键比较有 162 组回流投影指标变差，另有 27 组层组合变化。复跑完成后返回 2，保留阻塞。
- **先处理 SD_MOSI、SD_CS、SD_DAT2 和 C65 去耦回路。** 再用实叠层复核。J2 焊脚与屏尾极限余量 0.055 mm，电芯与折返余量 0.345 mm。板厂回参、供方图和 P01–P05 实测未齐。28 个测点中 15 个必须在托盘和电池装入前测量。

---

## 历史记录 · 以下按原日期保留，旧版状态已由上方接续

# 智能吧唧 · Intelligent Badge

**当前审计对象为 Pro 2.1 V12 六针版，2026-12-26 复验。** 主板与通信板均通过 KiCad 静态检查。装配、供电和整机功能尚未完成实测，**暂不投板、出生产钢网、下单或付款**。

[项目进度与下一步](PROGRESS.md) · [审计清单与复验命令](docs/audit/v12/README.md) · [硬件基线 c10e723](https://github.com/LeeeeeoShi/intelligent-badge/tree/c10e72303a637bce4a57bd73ee4d6628f53470eb/hardware/pro-2.1-v12-6pin)

## 本次交付

本次评审的是 **HD21023C18 非触控 QSPI 屏**、六针磁吸接口和 Link51 通信板。主板在本目录中仍名为 `Pro21_c50`，识别本版请看 J5 的富港料号。仓库里的 C16、Rev B 和 Rev C 仅供历史对照。

| 工程 | 原理图、布线与物料 | 12 月 26 日复验 |
| --- | --- | --- |
| [主板 Pro21_c50](hardware/pro-2.1-v12-6pin/Pro21_c50/) | [原理图](hardware/pro-2.1-v12-6pin/Pro21_c50/Pro21_c50.kicad_sch) · [PCB](hardware/pro-2.1-v12-6pin/Pro21_c50/Pro21_c50.kicad_pcb) · [BOM](hardware/pro-2.1-v12-6pin/Pro21_c50/位号BOM.csv) | 571 个网表引脚，ERC、DRC、未连接、图板差异均为 0 |
| [通信板 Link51](hardware/pro-2.1-v12-6pin/Link51/) | [原理图](hardware/pro-2.1-v12-6pin/Link51/Link51.kicad_sch) · [PCB](hardware/pro-2.1-v12-6pin/Link51/Link51.kicad_pcb) · [BOM](hardware/pro-2.1-v12-6pin/Link51/位号BOM.csv) | 57 个网表引脚，四项均为 0 |

- **屏幕母座 J5** 已换为富港 FG-FPC0509-18RL-TAG（C53457434），18P、0.50 mm、双侧接触。原座要求的露铜长度比屏尾长 0.50 mm。本版已更新封装、局部走线和 BOM，移开入口处的 R110。[逐脚对照](hardware/pro-2.1-v12-6pin/J5逐脚.csv)
- **外部磁吸 J2** 采用 0615240400 无耳母座。公母图纸与 PCB 的针距、孔径和焊盘标称值相符。内部 J9/J10 共八线，J9.2 系统地与 J9.3 磁吸回流须分开。[六针和板间核线表](hardware/pro-2.1-v12-6pin/六针核线.csv)

## 审计请先看这三处

1. **排线与焊脚。** J2 的 4、5、6 脚位于屏幕排线直进投影内，焊前名义伸出板面 0.50 mm。需测焊后净空、回折路径和外壳承托。磁极标记也需与实际电气脚号逐一对应。
2. **J5 钢网与屏尾。** 当前 20 个焊膏开口为暂定值。需取得对应后缀的分层图，核对端子、固定脚和同批次屏尾公差。
3. **供电与保护。** 重点复核 USB 默认电流下的充电待机、无电池启动、双源切换及 D7 第 5 脚浮接。未取得波形或实测数据，不能据 ERC/DRC 判断这些功能通过。

[查看尺寸和装配说明](hardware/pro-2.1-v12-6pin/README.md) · [查看风险、所需证据和审计反馈格式](docs/audit/v12/README.md)

![主板 F 面排线投影与六针母座焊脚位置](hardware/pro-2.1-v12-6pin/assembly.svg)

## 历史版本与产品路线

智能吧唧是面向收藏和佩戴的圆屏电子徽章。Lite 规划离线图片、短视频、时钟与姿态动效。Pro 路线还包括触控、语音、耳机直连和动态角色。Ultra 按订单定制。整机稳定 30 fps 及功能并发属于后续验收目标，本次硬件复验未覆盖这些指标。

| 文档 | 适用范围 |
| --- | --- |
| [C16 工程与审计](hardware/pro-2.1-c16/README.md) | 2026-12-20 历史快照。28 个未连接仅属于该快照 |
| [Rev B 审计报告](AUDIT_REPORT.md) | U1 钢网错位、底座干涉，Rev B 仍暂停贴片和装配 |
| [Rev C 大屏工程样机](hardware/rev-c/README.md) | 采购 BOM、STEP／STL、KiCad 台架转接板、显示与耳机验证 |
| [扫码网页](companion/web/README.md) · [iPhone 工程版](companion/ios/README.md) | 素材裁切、二维码与手机端联调 |
| [产品路线与打样计划](docs/mvp.md) | Lite、Pro、Ultra 的功能边界、开发顺序和验收 |
| [Ultra 定制菜单](docs/ultra-custom.md) | 可定制的项目、首批套餐、报价和交付 |
| [六触点磁吸底座参考](hardware/rev-b/README.md) | 触点、流光灯和底座维护参考 |
| [硬件选型与结构](docs/hardware.md) | 屏幕、主控、供电、传感器、外壳和 PCB |
| [量产圆屏、交互与耳机选型](docs/display-and-audio.md) | 在售样品、窄边框、30 fps 验收、耳机低成本路线与磁吸后盖 |
| [Rev C 台架电气接口](hardware/rev-c/electrical/interface.md) | 大屏 GPIO、FPC 电源、耳机模组及底座 |
| [固件与代码结构](docs/software.md) | 软件目录、角色状态机、素材和语音链路 |
| [Rev C 物料和报价表](hardware/rev-c/procurement/智能吧唧_RevC_采购BOM.xlsx) | 样品与 20／100／500 套询价、每档成本 |
| [项目沿革与资料来源](docs/background.md) | 早期电子怀表方案、角色交互商业计划、历史成本及进度记录 |
