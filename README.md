# CineJot Astra Studio · 影像志 PRO

把参考片拆成分镜，试做动效，跟着配乐调整画面，再把剪辑决定和成片一起交付。当前版本为 **v1.4.0-rc.1**。

[下载 Skill 安装包](downloads/CineJot-Astra-Studio-v1.4.0-rc.1.zip) · [查看 30 秒合辑](CineJot-Examples-Vol02/30s.mp4) · [使用指南](cinejot-astra-studio/README.md) · [案例实测记录](CineJot-Examples-Vol02/qa/REPORT.md)

[![海湾七号站，微缩海边铁路与橘白列车](CineJot-Examples-Vol02/stills/reel.jpg)](CineJot-Examples-Vol02/30s.mp4)

## 先试一个案例

下载仓库并完整解压，打开 `CineJot-Examples-Vol02/index.html` 即可在本地播放、跳转时间点和复制改编提示词。每个项目包含视频、原声、分镜、事件表与可编辑工程。

| 短片 | 时长 | 试着改一处 |
|---|---|---|
| [海湾七号站](CineJot-Examples-Vol02/01-bay/v01/final.mp4) | 10 秒 | 在 Blender 中改变列车涂装和机位 |
| [接住一颗星](CineJot-Examples-Vol02/02-flight/v01/final.mp4) | 12 秒 | 调整小猫抛起星星的弧线和眼神 |
| [野签](CineJot-Examples-Vol02/03-note/v01/final.mp4) | 9 秒 | 改写概念应用的花笺插画和收藏反馈 |
| [相位花园](CineJot-Examples-Vol02/04-pulse/v01/final.mp4) | 12 秒 | 换一段 WAV，比较三组频率控制值 |
| [边线以内](CineJot-Examples-Vol02/05-court/v01/final.mp4) | 10 秒 | 用同一条模拟轨迹检查两个视角的落点 |

[打开案例工程说明](CineJot-Examples-Vol02/README.md)，查看重绘、混音与校验步骤。示例中的车站和角色为虚构设定，网球片使用模拟数据。

## 安装 Skill

1. 解压[独立安装包](downloads/CineJot-Astra-Studio-v1.4.0-rc.1.zip)，或直接复制仓库中的 `cinejot-astra-studio` 目录。
2. 将完整目录放入项目的 `.agents/skills/` 或个人的 `~/.agents/skills/`，确保路径为 `.agents/skills/cinejot-astra-studio/SKILL.md`。
3. 在 Codex 中用 `$cinejot-astra-studio` 调用。可以从下方的请求开始。

> 用 $cinejot-astra-studio 分析《海湾七号站》，给出切镜时间、摄影机运动和声音事件。再将场景改为雪夜山口，保留 10 秒时长，先交三镜分镜表。

六个模块覆盖拉片、动效库、追踪合成、动画、音画设计和剪辑审片。具体入口见 [SKILL.md](cinejot-astra-studio/SKILL.md)。[单文件动效工作台](downloads/CineJot-Motion-Studio-v1.4.0-rc.1.html) 下载后可离线打开，包含 24 个组件。正式渲染的环境要求见[本地工具与时间码](cinejot-astra-studio/references/tool-selection.md)。
