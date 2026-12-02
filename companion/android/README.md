# 智能吧唧 Android

面向 Rev C Lite 的原生 Android 应用。支持图片及短片的圆屏预览、热点直传和校时。Android 9 起支持。取图用系统照片选择器或文档选择器，应用只读取本次选中的素材。

## 安装测试 APK

打开项目交付文件夹里的 `智能吧唧_Android_v0.2.0.apk`，按 Android 提示允许当前文件管理器安装应用。可用 ADB 时也可以执行 `adb install -r 智能吧唧_Android_v0.2.0.apk`。APK 为工程测试用签名。

热点连接和上传流程见[手机 App 使用说明](../README.md)。

## 从源码构建

用 Android Studio 打开本目录。项目使用 Android SDK 35、Build Tools 35.0.0、JDK 17 和 Gradle 8.11.1。在终端运行 `./gradlew :app:assembleDebug`，生成的 APK 位于 `app/build/outputs/apk/debug/app-debug.apk`。
