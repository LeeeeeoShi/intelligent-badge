# 智能吧唧 · Intelligent Badge

> **审计建议（2026-12-20）**：Rev B 暂停贴片和装配：U1 钢网错位，底座结构与 PCB 干涉。[查看证据、复核步骤和放行条件](AUDIT_REPORT.md)

面向二次元收藏与日常佩戴的圆屏电子徽章。Lite 和 Pro 是两款以共板为目标的量产版。Lite 离线显示图片、短视频和时间，雪花或流光根据姿态实时变化。Pro 增加电容触控、AI 语音、蓝牙耳机直连和 Live2D 风格动态角色，上传一张人物图即可生成带动作的角色，展示时可选图片、短视频或动态角色。Ultra 基于 Pro 按订单定制。


现行产品路线采用 2.1–2.2 英寸级窄边框 QSPI 圆屏，Lite 用非触控，Pro 用电容触控。两档的动态内容均以整机稳定 30 fps 为出样门槛，Pro 增测耳机直连、Wi-Fi 对话和触控并发。

| 文档 | 内容 |
| --- | --- |
| [Rev B审计报告](AUDIT_REPORT.md) | 2026-12-20复核：Rev B暂停贴片/装配，详见审计报告 |
| [Pro 2.1 V12 六针版](hardware/pro-2.1-v12-6pin/README.md) | 富港 18P 屏座、六针磁吸母座与 Link51 配套工程。两板电气检查通过，待实物装配验证 |
| [Pro 2.1 极简版 C16进度](PROGRESS.md) · [C16工程与审计](hardware/pro-2.1-c16/README.md) | 历史4层1.0mm候选：28未连接、ERC0、DRC ENC1板边2+缺courtyard34，不可投产 |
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
