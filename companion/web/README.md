# 智能吧唧扫码上手页

静态站点可用 `python3 -m http.server 8041 --directory companion/web` 预览。扫码入口用最终自有域名。开发示例 `http://localhost:8041/?model=pro&device=DEMO-0001`。`model` 可选 `lite`、`pro`、`ultra`，`device` 是公开设备编号，不用来认证或认领设备。

网页通过 Canvas 在本机将图片居中裁成 360 × 360 并导出 JPEG。当前支持扫码参数和上手说明。后续在确定域名和 App ID 后配置 HTTPS Universal Links、App Store 链接及账号服务。当前目录可作为 Vercel 静态项目根目录，无构建步骤。

设备端与手机联调单独进行。扫码网页当前不包含账号登录、设备配对、上传视频或 AI 服务端。iPhone App 的蓝牙上传依赖定版后的固件协议和实物。Pro 耳机配对在吧唧上发起。
