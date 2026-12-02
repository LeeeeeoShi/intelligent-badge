# 智能吧唧 · Intelligent Badge

面向二次元收藏与日常佩戴的圆屏电子徽章。Lite 和 Pro 是两款以共板为目标的量产版。Lite 离线显示图片、短视频和时间，雪花或流光根据姿态实时变化。Pro 增加电容触控、AI 语音、蓝牙耳机直连和 Live2D 风格动态角色，上传一张人物图即可生成带动作的角色，展示时可选图片、短视频或动态角色。Ultra 基于 Pro 按订单定制。

现行产品路线采用 2.1–2.2 英寸级窄边框 QSPI 圆屏，Lite 用非触控，Pro 用电容触控。两档的动态内容均以整机稳定 30 fps 为出样门槛，Pro 增测耳机直连、Wi-Fi 对话和触控并发。

| 文档 | 内容 |
| --- | --- |
| [Lite 样机固件](firmware/lite/README.md) | 点屏、按键、时钟、六轴动效、设备局域网传图和短片 |
| [Lite P0 主板与装配](hardware/rev-c/electrical/lite-mainboard/README.md) | 四层 KiCad、装配 BOM、屏背光和底座接口 |
| [Pro 交互原型](companion/pro-lab/README.md) | 图片、短片、角色动作、听写及可配置的模型对话 |
| [Rev C 大屏工程样机](hardware/rev-c/README.md) | 采购 BOM、STEP／STL、KiCad 台架转接板、显示与耳机验证 |
| [Android 和 iOS 手机 App](companion/README.md) · [扫码上手页](companion/web/README.md) | Lite 的圆屏素材预览、Wi-Fi 直传与校时 |
| [产品路线与打样计划](docs/mvp.md) | Lite、Pro、Ultra 的功能边界、开发顺序和验收 |
| [Ultra 定制菜单](docs/ultra-custom.md) | 可定制的项目、首批套餐、报价和交付 |
| [六触点磁吸底座参考](hardware/rev-b/README.md) | 触点、流光灯和底座维护参考 |
| [硬件选型与结构](docs/hardware.md) | 屏幕、主控、供电、传感器、外壳和 PCB |
| [量产圆屏、交互与耳机选型](docs/display-and-audio.md) | 在售样品、窄边框、30 fps 验收、耳机低成本路线与磁吸后盖 |
| [Rev C 台架电气接口](hardware/rev-c/electrical/interface.md) | 大屏 GPIO、FPC 电源、耳机模组及底座 |
| [固件与代码结构](docs/software.md) | 软件目录、角色状态机、素材和语音链路 |
| [Rev C 物料和报价表](hardware/rev-c/procurement/智能吧唧_RevC_采购BOM.xlsx) | 样品与 20／100／500 套询价、每档成本 |
| [项目沿革与资料来源](docs/background.md) | 早期电子怀表方案、角色交互商业计划、历史成本及进度记录 |
