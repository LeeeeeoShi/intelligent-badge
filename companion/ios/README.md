# 智能吧唧 iOS

原生 SwiftUI 工程，支持 iPhone 和 iPad，系统要求 iOS／iPadOS 17 或更新。素材在手机剪裁，随后通过 Rev C Lite 的 Wi-Fi 热点上传。接入流程见[手机 App 使用说明](../README.md)。

## 在 Xcode 运行

从 iOS 交付包解压后打开 `BadgeCompanion.xcodeproj`。使用仓库源码时，用 XcodeGen 运行 `xcodegen generate` 生成同一工程。

选中 `BadgeCompanion` target，在 Signing & Capabilities 选自己的开发团队。若当前团队无法注册默认 Bundle ID，换成团队可用的唯一 ID。连接 iPhone，在 Xcode 选设备后 Run。第一次点「检查连接」时允许本地网络访问。

此交付包含完整 Xcode 源码工程。当前工作机只有 macOS Command Line Tools，真机签名和 IPA 需要带 iOS SDK 的完整 Xcode 以及 Apple 团队签名。
