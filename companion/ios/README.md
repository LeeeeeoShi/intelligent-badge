# iPhone 工程版

首版源码包含本机裁图、预览、导出和 BLE 工程设备发现。扫描服务 UUID `C01F6AB4-4FC4-4FEA-A5D4-06779AA84927`，已有固件不广播此服务时不会出现在列表。设备配对、账号和上传需要设备端共同联调。

使用完整 Xcode 和 XcodeGen，从本目录运行 `xcodegen generate`，打开生成的 `BadgeCompanion.xcodeproj`。真机运行时在 Signing 选择自己的开发团队。`dev.intelligentbadge.companion` 是工程 Bundle ID，正式发布要匹配真正的 Team ID、签名与自有域名。
