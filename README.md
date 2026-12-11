# 智能吧唧 · Intelligent Badge

面向二次元收藏与日常佩戴的圆屏电子徽章。Lite 和 Pro 是两款共用主板的量产版。Lite 离线显示图片、短视频和时间，雪花或流光根据姿态实时变化。Pro 加入 AI 语音和 Live2D 风格动态角色，上传一张人物图即可生成带动作的角色，展示时可选图片、短视频或动态角色。Ultra 基于 Pro 按订单定制。

首个样机以约 58 mm 外径为参考，采用 ESP32-S3、1.28 英寸圆屏、六轴 IMU 和侧键。Rev B 已完成共用主板和磁吸底座的工程设计，待实物打样验证。


[智能吧唧 Rev D P3 工程与出板前检查](hardware/rev-d/README.md) 含 KiCad、BOM、贴片坐标、Gerber 评审包、嘉立创 USB 阻抗核算及首板测试清单。

| 文档 | 内容 |
| --- | --- |
| [产品路线与打样计划](docs/mvp.md) | Lite、Pro、Ultra 的功能边界、开发顺序和验收 |
| [Ultra 定制菜单](docs/ultra-custom.md) | 可定制的项目、首批套餐、报价和交付 |
| [Rev B 磁吸底座与主板](hardware/rev-b/README.md) · [完整交付包](hardware/intelligent-badge-rev-b-delivery.zip) | KiCad 源工程、Gerber、钻孔、结构 STL、装配表和灯带固件 |
| [硬件选型与结构](docs/hardware.md) | 屏幕、主控、供电、传感器、外壳和 PCB |
| [首版物料与接口](docs/hardware-bom.md) | 候选料号、单台用量、Lite / Pro 贴装差异和 GPIO 草案 |
| [固件与代码结构](docs/software.md) | 软件目录、角色状态机、素材和语音链路 |
| [物料与成本估算](docs/cost.md) | 样机预算、三档单台成本和小批核算 |
| [项目沿革与资料来源](docs/background.md) | 早期电子怀表方案、角色交互商业计划、历史成本及进度记录 |
