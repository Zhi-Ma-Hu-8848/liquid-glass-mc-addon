# 液态玻璃控件库

在网易版《我的世界》里试用 21 个独立的液态玻璃控件。开关按下时会放大，拖动滑杆时数字跟着滚动，松手后镜片回弹。展示页 2 使用不透明背景，原展厅和世界时钟可折射游戏画面。

| 进入世界后 | 功能 |
| --- | --- |
| **K** | 打开展示页 2，用 ←、→ 或滚轮翻页，按 1–5 切换分类 |
| **L** | 进入原版展厅，查看基础控件、输入选择、菜单弹层和动态展示 |
| **G** | 打开世界时钟，调整折射、配色和固定位置 |

展示页 2 只演示交互反馈。支付、订阅等示例不会触发实际操作。需要替换游戏内设置页时，可使用独立的 [澄明设置](https://github.com/Zhi-Ma-Hu-8848/opal-settings-mc-addon)。

## 加载 1.3.0

1. 使用网易 Windows 基岩版 **3.10.0.448891**，选择 **OpenGL** 渲染引擎。
2. [下载源码包](https://github.com/Zhi-Ma-Hu-8848/liquid-glass-mc-addon/archive/refs/heads/main.zip) 并解压，在开发环境为同一个世界加载 [行为包](../addon/behavior_pack/) 和 [资源包](../addon/resource_pack/)。
3. 进入世界后按 **K**。按 **Esc** 可收起弹层或退出展示页。

本控件库与澄明设置都提供 `graphics_settings/post_process.json`，建议分开加载，避免覆盖。其他渲染引擎和移动设备尚未验证。

## 许可与致谢

项目原创部分采用 [MIT 许可](../LICENSE)，允许修改、再分发和商用。分发副本或实质性部分时，请保留版权和许可声明。单独打包 `addon/` 时，请一并附上根目录的 `LICENSE` 和 [THIRD_PARTY_NOTICES.txt](../THIRD_PARTY_NOTICES.txt)。

玻璃渲染和动效改编自 Bilal Abdullah Gürşen 的 [Liquid Glass](https://github.com/bilalgursen/liquid-glass/tree/eb79ea775ff7f099145a2731c4468dc756337fbf)，包内保留了[上游许可](../addon/resource_pack/LICENSE-liquid-glass.txt)。第三方声明列出了边缘折射、波浪、涟漪、滚动数字和字形的来源与适用条款。

本项目由社区独立开发，与 Mojang、Microsoft 及网易均无隶属关系。
