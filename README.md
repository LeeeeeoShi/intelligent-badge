# 智能吧唧 PRO 2.1 · R5 AI19 双板审图

**最新原生目录为 revAI19，限审图，投产 HOLD。** 主板 5 处阻值调整，复查双源切换、热插电荷和挂起余量。本机与外盘复开后严格 ERC、DRC、飞线均为 0。Link51 七个原件未改。请勿混用下方历史版本的 BOM 与电气结论。

[下载原生包与复验材料](hardware/r5-ai19-review/R5-AI19-review-HOLD.zip) · [交接与接线](hardware/r5-ai19-review/README.md) · [电源代价和未关闭风险](hardware/r5-ai19-review/POWER.md) · [逐件 BOM](hardware/r5-ai19-review/AI19_双板逐件核对.xlsx) · [30 项全板检查](hardware/r5-ai19-review/30项全板检查.csv) · [原检查单追溯](hardware/r5-ai19-review/清单追溯)

特定工况下 U24 闭锁和拔出释放由负转正。D10 短路会损害桥检测，弱源、高回灌、挂起静耗、热插与温保仍有未关闭条件。J3、R91 禁贴。电池只接 J8。原生坐标含禁贴位，禁止直接投线。

![AI19 主板顶面和背面](hardware/r5-ai19-review/preview.png)

---

## 智能吧唧 PRO 2.1 · R5 AI18.1 双板审图

**最新原生目录为 revAI18R1，限审图，投产 HOLD。** 主板 10 处阻值调整，修正 5 个图纸标注。本机与外盘复开后严格 ERC、DRC、飞线均为 0。Link51 七个原件未改。请勿混用下方历史版本的 BOM 与电气结论。

[下载原生包与复验材料](hardware/r5-ai18-review/R5-AI18-review-HOLD.zip) · [交接与接线](hardware/r5-ai18-review/README.md) · [电源代价和未关闭风险](hardware/r5-ai18-review/POWER.md) · [逐件 BOM](hardware/r5-ai18-review/AI18_双板逐件核对.xlsx) · [30 项全板检查](hardware/r5-ai18-review/30项全板检查.csv) · [原检查单追溯](hardware/r5-ai18-review/清单追溯)

旧版指定的 U24 闭锁、拔出释放和 ACT_N 低态预算反例已有改善。D10 短路会损害桥检测，弱源、高回灌、挂起静耗、热插与温保仍有未关闭条件。J3、R91 禁贴。电池只接 J8。原生坐标含禁贴位，禁止直接投线。

![AI18 主板顶面和背面](hardware/r5-ai18-review/preview.png)

---

## 智能吧唧 PRO 2.1 · R5 AI17 双板审图

**最新工程为 AI17，限审图，投产 HOLD。** 主板 14 处换料、6 处位置微调，已修复中间版本的连线和间距错误。重铺保存、本机和外盘复开后严格 ERC、DRC、飞线均为 0。Link51 七个原生文件只读核对未变。

[原生工程与全套证据 ZIP](hardware/r5-ai17-review/R5-AI17-review-HOLD.zip) · [详细交接与接线](hardware/r5-ai17-review/README.md) · [电源风险和复验条件](hardware/r5-ai17-review/POWER.md) · [逐件 BOM](hardware/r5-ai17-review/AI17_双板逐件核对.xlsx) · [30 项检查](hardware/r5-ai17-review/30项全板检查.csv) · [检查单追溯](hardware/r5-ai17-review/清单追溯)

D10 短路、弱源、热插拔、挂起和温保仍有失效条件。J3、R91 禁贴，电池只接 J8。原生贴装表含禁贴位，禁止直接投线。旧版仅保留作追溯。

![AI17 顶面与背面](hardware/r5-ai17-review/preview.png)

---

## 智能吧唧 PRO 2.1 · R5 AI16B 双板审图

**D03 全板复审已更新，仍为 HOLD。** 主板、Link51 与逐件 BOM 沿用 D01。两板 248 个位号、814 个盘及 606 组回流已核。阻焊桥归属以 D03 更正表为准。供电切换、温保、上电状态和装配有未关闭风险。

[全板交接和复验](hardware/r5-ai16b-d03/README.md) · [30 项验收表](hardware/r5-ai16b-d03/30项全板检查.csv) · [双板接线及装配](hardware/r5-ai16b-d03/两板互连/README.md) · [D03 复审 ZIP](hardware/r5-ai16b-d03/R5-AI16B-D03-review.zip)

**D02 电源补审已更新，主板及 BOM 沿用 D01。** 补算双 CC 挂起电流、D10 硬短与残压释放，分别审核冷启动和底座已供电时的 USB 插入。异常分支存在超限反例，维持 HOLD。

[电源补审](hardware/r5-ai16b-d02/README.md) · [30 项后续处理表](hardware/r5-ai16b-d02/未完项与复验入口.csv) · [补审附件与复算脚本 ZIP](hardware/r5-ai16b-d02/R5-AI16B-D02-review.zip)

**HOLD，限工程复核。** 禁止据此投板、采购、上电或烧录。主板严格 ERC、DRC、飞线均为 0，实物试验仍为 0/33。Link51 原生 7 个文件保持原样。

[原生工程与证据包](hardware/r5-ai16b-review/R5-AI16B-review-HOLD.zip) · [双板逐件核对 Excel](hardware/r5-ai16b-review/AI16B_双板逐件核对.xlsx) · [49 页图册](hardware/r5-ai16b-review/R5-AI16B-review.pdf) · [接口与接手步骤](hardware/r5-ai16b-review/HANDOVER.md) · [两本检查单和复验](hardware/r5-ai16b-review/CHECKS.md) · [风险和反例](hardware/r5-ai16b-review/RISKS.md)

补齐屏幕五路复位下拉，改善稳压器输出去耦，调整功放选声道电阻。电池改以 J8 三线直焊为候选，J3 和 R91 禁贴。修订 J5 膏窗及全板位号，原理图第 9 页避开标题栏。详见 [本版入口](hardware/r5-ai16b-review/README.md)。

---

## 历史版本

下方 AI15 及更早内容只适用于各自版本。

# 智能吧唧 Pro 2.1 · R5 AI15 双板审图

**当前交付为 HOLD。** 本版用于工程复核，未放行投板、采购、上电或烧录。Link51 保持受保护的原版。

[下载原生审图包](hardware/r5-ai15-review/R5-AI15-review-HOLD.zip) · [49 页双板图册](hardware/r5-ai15-review/R5-AI15-review.pdf) · [交接步骤](hardware/r5-ai15-review/HANDOVER.md) · [逐层复验](hardware/r5-ai15-review/CHECKS.md) · [风险与反例](hardware/r5-ai15-review/RISKS.md)

主板 13 处换料，改善启动、弱底座切换和挂起余量。原生 R91 去膏，十处固定轮廓避开阻焊开窗。两处重铺及本机、外盘各自复开后严格 ERC、DRC、飞线均为 0。实测仍缺失。

[691 项双证据](hardware/r5-ai15-review/19_最终验收/AI15_691项逐行证据定位.csv) · [30 项验收和反馈要求](hardware/r5-ai15-review/ACCEPTANCE.md) · [审图入口](hardware/r5-ai15-review/README.md)

---

## 历史版本

下方 AI14 及更早内容只适用于对应版本。

# 智能吧唧 Pro 2.1 · R5 AI14 双板审图

**HOLD，存在阻塞，须整改。** 当前主板为 revAI14，Link51 只读。仅供工程检查。未放行投产、采购、上电或烧录。

[下载双板原生工程与检查包](hardware/r5-ai14-review/R5-AI14-review-HOLD.zip) · [49 页审图 PDF](hardware/r5-ai14-review/R5-AI14-review.pdf) · [SHA256](hardware/r5-ai14-review/SHA256SUMS) · [审图目录](hardware/r5-ai14-review/)

- [改动清单](hardware/r5-ai14-review/CHANGES.md) 与 [电源风险](hardware/r5-ai14-review/RISKS.md) 说明 D10 检测隔离、桥启动、挂起、双源切换以及 R125 的筛选条件。原有 VDD 三组回流已恢复。快启动、弱源回灌、R91 封窗及六针错位仍须复核。
- [接手步骤](hardware/r5-ai14-review/HANDOVER.md) 与 [检查证据](hardware/r5-ai14-review/CHECKS.md) 包含保存、重铺、两地复开和数字实铜核查。严格 ERC、DRC 和飞线均为 0，单文件格式另有 19 警告和 19 信息。
- [698 项双证据表](hardware/r5-ai14-review/19_最终验收/AI14_698项逐行证据定位.csv) 和 [范围说明](hardware/r5-ai14-review/REVIEW.md) 记录新增 7 项限定核符及剩余 691 项缺口。按 [30 项验收](hardware/r5-ai14-review/ACCEPTANCE.md) 填写 [反馈表](hardware/r5-ai14-review/review.csv)，实测 0/33。

---

## 历史版本

以下保留 AI13 和更早的记录，结论和文件仅适用于各自版本。

# 智能吧唧 Pro 2.1 · R5 AI13 双板审图

**主板 AI13 + Link51　·　HOLD，存在阻塞，须整改。** 当前只供审图，未授权投产、上电或烧录。

[下载嘉立创专业版原生工程和检查包](hardware/r5-ai13-review/R5-AI13-review-HOLD.zip) · [49 页审图 PDF](hardware/r5-ai13-review/R5-AI13-review.pdf) · [文件校验值](hardware/r5-ai13-review/SHA256SUMS)

- **先看改动**　[AI12 → AI13 换料与取舍](hardware/r5-ai13-review/CHANGES.md) · [电源计算与反例](hardware/r5-ai13-review/06_供电与功耗/AI13_供电复核.md)
- **复验工程**　[接手步骤及图页索引](hardware/r5-ai13-review/HANDOVER.md) · [检查方法、文件名及预期结果](hardware/r5-ai13-review/CHECKS.md)
- **给出审图意见**　[电源、装配和工艺风险](hardware/r5-ai13-review/RISKS.md) · [30 项验收要求](hardware/r5-ai13-review/ACCEPTANCE.md) · [反馈表](hardware/r5-ai13-review/review.csv)

[824 项复核说明](hardware/r5-ai13-review/REVIEW.md) · [逐条证据和缺口](hardware/r5-ai13-review/19_最终验收/AI13_824项逐条复核.csv) · [A4 双面定位图](hardware/r5-ai13-review/15_机械干涉检查/AI13_A4双面定位_HOLD.pdf)

[143 项风险处置](hardware/r5-ai13-review/19_最终验收/AI13_143项风险处置.csv) · [572 项补证复查](hardware/r5-ai13-review/19_最终验收/AI13_572项补证复查.csv)

AI13 调整 R15、R85、C105、R87 和 R88，修改 UART_TX，增加 5 个地孔。弱底座 4 V、内下拉开路、200 µA 注入的 576 组计算均可交越，210 µA 仍有 72 组无法恢复。快启动、D10 短路、挂起和主机权限仍需复核。两处 GND 重铺，保存并关闭后本机和外盘分别重开，严格 ERC、DRC、飞线均为 0。独立格式检查 19 警告、19 信息另列。Link51 原件未改。715 个原行新增 17 项限定核符，698 行保留缺口。实测 0/33。

[进入 AI13 完整审图目录](hardware/r5-ai13-review/)

---

## 历史版本

以下保留 AI12 和更早的记录，版本、料号和复核状态仅对应各自的工程。

# 智能吧唧 Pro 2.1 · R5 AI12 双板审图

**主板 AI12 + Link51　·　HOLD，存在阻塞，须整改。** 当前只供审图，未授权投产、上电或烧录。

[下载嘉立创专业版原生工程和检查包](hardware/r5-ai12-review/R5-AI12-review-HOLD.zip) · [49 页审图 PDF](hardware/r5-ai12-review/R5-AI12-review.pdf) · [文件校验值](hardware/r5-ai12-review/SHA256SUMS)

- **先看改动**　[AI11 → AI12 换料与取舍](hardware/r5-ai12-review/CHANGES.md) · [电源计算与反例](hardware/r5-ai12-review/06_供电与功耗/AI12_供电复核.md)
- **复验工程**　[接手步骤及图页索引](hardware/r5-ai12-review/HANDOVER.md) · [检查方法、文件名及预期结果](hardware/r5-ai12-review/CHECKS.md)
- **给出审图意见**　[电源、装配和工艺风险](hardware/r5-ai12-review/RISKS.md) · [30 项验收要求](hardware/r5-ai12-review/ACCEPTANCE.md) · [反馈表](hardware/r5-ai12-review/review.csv)

[824 项复核说明](hardware/r5-ai12-review/REVIEW.md) · [逐条证据和缺口](hardware/r5-ai12-review/19_最终验收/AI12_824项逐条复核.csv) · [A4 双面定位图](hardware/r5-ai12-review/15_机械干涉检查/AI12_A4双面定位_HOLD.pdf)

AI12 更换 R87、R88 和 C56，保留主机取电限制及 R91 禁贴。150 µA 回灌模型中无法越阈由 648/1728 降为 0/1728。弱底座和高回灌仍有反例，桥轨快速启动时仍可能超出预算。两处 GND 重铺，保存、关闭并在本机和外盘分别重开，严格 ERC、DRC、飞线均为 0。Link51 原件未改。实物验证 0/33。

[进入 AI12 完整审图目录](hardware/r5-ai12-review/)

---

## 历史版本

以下保留 AI11 和更早的记录，版本、料号和复核状态仅对应各自的工程。

# 智能吧唧 Pro 2.1 · R5 AI11 双板审图

**主板 AI11 + Link51　·　HOLD，存在阻塞，须整改。** 当前只供审图，未授权投产、上电或烧录。

[下载嘉立创专业版原生工程和检查包](hardware/r5-ai11-review/R5-AI11-review-HOLD.zip) · [49 页审图 PDF](hardware/r5-ai11-review/R5-AI11-review.pdf) · [文件校验值](hardware/r5-ai11-review/SHA256SUMS)

- **先看改动**　[AI09 → AI11 逐项说明与孔位叠图](hardware/r5-ai11-review/CHANGES.md) · [电源计算与反例](hardware/r5-ai11-review/06_供电与功耗/AI11_供电复核.md)
- **复验工程**　[接手步骤及图页索引](hardware/r5-ai11-review/HANDOVER.md) · [检查方法、文件名及预期结果](hardware/r5-ai11-review/CHECKS.md)
- **给出审图意见**　[电源、装配和工艺风险](hardware/r5-ai11-review/RISKS.md) · [30 项验收要求](hardware/r5-ai11-review/ACCEPTANCE.md) · [反馈表](hardware/r5-ai11-review/review.csv)

R116 改为 33 kΩ，C56 改为 8.2 nF，底座电源局部加宽，U5 和 C222 地孔移离焊接开窗。主板两处地铜重建后保存，关闭并在本机和外盘分别重开，严格 ERC、DRC、飞线均为 0。Link51 沿用只读基线。仍需核实主机许可、热插拔和反灌、六针错位、屏尾与壳体配合。实物验证 0/33。

[进入 AI11 完整审图目录](hardware/r5-ai11-review/)

---

## 历史版本

以下保留 AI09 和更早的记录，版本、料号和复核状态仅对应各自的工程。

# 智能吧唧 Pro 2.1 · R5 双板工程审图版

**2027-01-01 · AI09 主板 + Link51 · HOLD，禁止投产与上电。** [审图重点与双面预览](hardware/r5-ai09-review/) · [嘉立创专业版原生工程与检查证据](hardware/r5-ai09-review/R5-AI09-review-HOLD.zip) · [49 页审图 PDF](hardware/r5-ai09-review/R5-AI09-review.pdf) · [反馈表](hardware/r5-ai09-review/review.csv)

当前主板为四层，已重铺、保存、关闭并重开，严格 ERC、DRC 和飞线均为 0。请优先审查充电准入、启动浪涌、双源反灌、六针错位与整机干涉。

**AI09 交接 D01**　[工程入口与图页导航](hardware/r5-ai09-review/HANDOVER.md) · [检查步骤与复验判据](hardware/r5-ai09-review/CHECKS.md) · [充电、切换与结构风险](hardware/r5-ai09-review/RISKS.md) · [30 项验收与证据](hardware/r5-ai09-review/ACCEPTANCE.md)

审图请使用同一提交的 ZIP 和校验清单。配套板只读，实物验证 0/33。以下保留历史版本记录。

---

# 智能吧唧 Pro 2.1 · R42E 硬件试排

**2026-12-29 · HOLD，未放行。** [工程与复跑方法](hardware/r42e-review/README.md) · [复验和问题](hardware/r42e-review/复验记录.md) · [后续计划](hardware/r42e-review/下一步.csv) · [四层 D 版](hardware/r42d-review/README.md)

主板 54140edc，Link51 313087a1。改为八层试排，器件位置仍沿用 D。两板数字一致性通过。原 162 组回流退化剩 BRIDGE_RTS 三组。下一步重排 R101/R102 和 SD1 去耦，核 27 路供电增量与板厂叠层。模型厚 18.76 mm，依赖尚未确版的 4.18 mm 电池包。禁止投板、付款、采购或烧录。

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
