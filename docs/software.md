# 固件与代码结构

建议用 ESP-IDF 和 C/C++。Lite 先实现本地角色状态机、按键、显示和电源管理。Pro 在同一工程中加动作与语音，Ultra 替换屏幕驱动并沿用上层交互。

## 建议目录

```text
firmware/
  main/                    # 启动和模块初始化
  components/
    board/                 # 引脚、屏幕参数、硬件能力
    drivers/               # 显示、背光、按键，后续接触控、加速度计和音频
    character/             # 角色状态机、事件、动效映射
    player/                # 读取动画帧、按节奏送屏
    power/                 # 熄屏、唤醒、电量和低电量反馈
    storage/               # 保存角色、亮度，校验角色包
    voice/                 # Pro 的录放、取消、超时和断网回退
  configs/                 # Lite、Pro、Ultra 的 sdkconfig.defaults 和板型配置
assets/
  characters/              # 素材源文件、角色清单和授权记录
tools/
  pack_assets.py           # 检查尺寸、帧率、闪存预算并生成固件素材
tests/
  character/               # 不依赖设备的状态切换测试
  device/                  # 点屏、按键与休眠的实机验收记录
```

从 `board/`、屏幕和按键驱动、`character/` 与 `player/` 开始。完成点亮后增加 `power/` 和 `storage/`。有 Pro 样机时再建语音模块和服务端目录。板型配置携带屏幕与输入能力，同一个角色包可渲染到不同尺寸。

## 角色和素材

- 按键、触摸和敲击先变成统一事件，再由角色状态机处理。Lite 的主路径是「熄屏 → 待机 → 播放反馈 → 待机」。低电量时播放短提示并允许熄屏。输入需要消抖，长按与短按互斥。
- 每个角色包有 `id`、`version`、`clips` 与对应的帧率、帧尺寸、透明或背景处理方式。先用可在桌面预览的 PNG 序列制作，打包后输出 RGB565 或压缩好的局部帧。为资源缺失准备固件内置的默认角色。
- 每个角色包随源素材记录美术、台词、配音及合成声线的来源和许可。发布前核对授权是否覆盖硬件分发、语音合成、地区和期限，并留可下架的角色包版本号。
- 240 × 240 的 RGB565 全屏帧约 115 KB，12 fps 约 1.38 MB/s，3 秒原始帧约 4.15 MB。静态背景和较小的角色区域能减少闪存占用和刷新流量。首版先试 12 fps，用 `esp_lcd` 和 SPI DMA 分块刷新，再用实测决定画幅、帧率和编码。超出预算的素材在打包时直接报错。[Espressif GC9A01 驱动](https://components.espressif.com/components/espressif/esp_lcd_gc9a01)。
- 设置存入 NVS，角色暂随固件写入。后续做 OTA 时预留两个应用槽、素材区和回滚空间，使用签名更新，并在新版本通过开机自检后标记成功。[Espressif 分区说明](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/partition-tables.html)、[OTA 与回滚](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html)。

## Pro 语音与 Ultra 扩展

Pro 先用按住侧键录音、松手提交的半双工交互。侧键短按触发本地反馈，切换角色改用触控菜单。设备经 Wi-Fi 把短音频发给 HTTPS 服务，由服务处理语音识别、角色回复、语音合成，再把音频和一个有限集合中的表情标签返回。模型服务密钥存于服务端，设备请求有时限。录音时长先限制到 8 秒，麦克风指示灯只在实际录音时点亮，等待回复用独立的画面提示。

Pro 的一键静音先用触屏按钮验证。录音中触发时立即停录，丢弃尚未提交的音频。等待或播放中触发时取消本地等待或播放，并忽略迟到的响应。静音保持到用户主动解除，期间保留离线动效。

先用固定回复和测试音频验收状态流，再换真实服务。网络失败时，Lite 的待机与按键反馈仍可用。语音原始录音默认仅用于本次请求。Ultra 如启用角色记忆，先验证用户主动开启、查看、清除和关闭的流程。
