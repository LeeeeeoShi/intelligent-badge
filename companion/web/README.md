# 智能吧唧扫码上手页

静态站点可用 `python3 -m http.server 8041 --directory companion/web` 预览。扫码入口用最终自有域名。开发示例 `http://localhost:8041/?model=pro&device=DEMO-0001`。`model` 可选 `lite`、`pro`、`ultra`，`device` 是公开设备编号，不用来认证或认领设备。

网页通过 Canvas 在本机将图片居中裁成 360 × 360 并导出 JPEG。当前支持扫码参数和上手说明。后续在确定域名和 App ID 后配置 HTTPS Universal Links、App Store 链接及账号服务。当前目录可作为 Vercel 静态项目根目录，无构建步骤。

设备端传图、短片和校时使用 Android 或 iOS App，也可在连入 Lite 热点后打开吧唧自带网页。Pro 的耳机配对在吧唧上发起。 [手机 App](../README.md) · [Lite 固件](../../firmware/lite/README.md)
