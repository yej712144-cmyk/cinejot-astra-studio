# CineJot Astra Studio · 影像志 PRO

**给 Codex 的影像创作工具箱。** 从拆解参考片、制作动效和三维动画，到配乐、剪辑与审片。也可以只用浏览器做一支 3 秒片头。

[**下载体验包 · 4.2 MB**](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Start-v1.4.0-rc.1.zip)　·　[只安装 Skill · 113 KB](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Astra-Studio-v1.4.0-rc.1.zip)　·　[下载完整工程](https://github.com/yej712144-cmyk/cinejot-astra-studio/archive/refs/heads/main.zip)　·　[English](README.en.md)

<a href="https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/30s.mp4">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="CineJot-Examples-Vol02/stills/reel.jpg">
    <img src="docs/preview.gif" width="100%" alt="五支短片节选。列车驶过微缩车站，小猫接住星星，花笺加入收藏，粒子随音乐绽放，网球落点慢放。">
  </picture>
</a>

[下载 30 秒有声合辑](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/30s.mp4)　·　[五个案例的制作说明](CineJot-Examples-Vol02/README.md)　·　[测试记录](docs/checks.md)

## 先做一支片头

1. 完整解压[体验包](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Start-v1.4.0-rc.1.zip)，打开 `CineJot-Start/index.html`。体验页可离线使用，无需安装 Python 或 Blender。
2. 在「给短片做一个片头」中输入片名，试试潮汐、杂志和远山。拖动时间轴，保存一张 PNG 或一份 JSON。
3. 点「动效工作台」，选择「导入参数」。在 24 个组件中继续试验，调整画幅、颜色和时长。浏览器录制的是无声预览，正式 MP4 的导出方式见[渲染说明](cinejot-astra-studio/references/tool-selection.md)。

## 把 Skill 装进 Codex

体验包已经包含完整 Skill。也可以单独下载[安装包](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Astra-Studio-v1.4.0-rc.1.zip)。将解压后的 `cinejot-astra-studio` 文件夹复制到下面任一位置。

| 使用范围 | 最终入口文件 |
| --- | --- |
| 当前项目 | `.agents/skills/cinejot-astra-studio/SKILL.md` |
| 个人使用 | `~/.agents/skills/cinejot-astra-studio/SKILL.md` |
| Windows 个人目录 | `%USERPROFILE%\.agents\skills\cinejot-astra-studio\SKILL.md` |

已有旧版时，先备份至技能目录之外。重新打开项目，在 Codex 中试这条**无需素材**的请求。

```text
用 $cinejot-astra-studio 给一盏折纸灯设计 6 秒、24 fps 的竖屏短片。
用三个镜头讲清折叠、展开和亮灯。第三镜在第 4 秒开始，开关声与灯光同时出现。
只交分镜 CSV 和声音事件 CSV，检查两张表能否对齐，先不渲染。
```

可以对照[分镜样表](cinejot-astra-studio/examples/storyboard.csv)和[声音样表](cinejot-astra-studio/examples/audio-cues.csv)，检查三镜是否连续，亮灯和开关声是否都在第 4 秒。

## 六个模块怎么用

| 有什么素材 | 想得到什么 | 使用方法 |
| --- | --- | --- |
| 一支参考片 | 带时间码的分镜、运镜、转场和声音设计 | [拉片分析](cinejot-astra-studio/references/video-analyst.md) |
| 一个喜欢的动效 | 可改文字、颜色和时长的组件 | [动效设计](cinejot-astra-studio/references/motion-architect.md) |
| 一段实拍和指定目标 | 逐帧轨迹、遮挡记录与合成预览 | [追踪合成](cinejot-astra-studio/references/vfx-director.md) |
| 一句话或草图 | 角色动画、三维场景或可编辑分镜 | [动画制作](cinejot-astra-studio/references/animation-studio.md) |
| 一段音乐 | 频带数据、卡点时间表与音乐驱动的画面 | [音画设计](cinejot-astra-studio/references/audio-director.md) |
| 口播、初剪或批注 | 粗剪、字幕、修订对照与审片报告 | [剪辑审片](cinejot-astra-studio/references/creative-reviewer.md) |

[复制六种请求](cinejot-astra-studio/examples/quick-start.md) · [查看依赖与自检](cinejot-astra-studio/README.md)

## 五个可编辑案例

[完整工程](https://github.com/yej712144-cmyk/cinejot-astra-studio/archive/refs/heads/main.zip)内的 `CineJot-Examples-Vol02/index.html` 可以离线逐片播放、跳到关键动作、复制改编提示词。每个案例都有独立画面、原声、分镜和时间表。下面的片名直接链接到 MP4。

| 短片 | 规格 | 可以先改哪里 |
| --- | --- | --- |
| [海湾七号站](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/01-bay/v01/final.mp4) | 10 秒 · 横屏 | [打开 Blender 工程](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/01-bay/Bay07.blend)，改变车身颜色或机位 |
| [接住一颗星](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/02-flight/v01/final.mp4) | 12 秒 · 横屏 | 调整[小猫的动作](CineJot-Examples-Vol02/code/flight.py)，让目光跟随星星 |
| [野签](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/03-note/v01/final.mp4) | 9 秒 · 竖屏 | 改写[概念应用的收藏反馈](CineJot-Examples-Vol02/code/note.py) |
| [相位花园](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/04-pulse/v01/final.mp4) | 12 秒 · 方形 | 换一段 WAV，对比[逐帧控制量](CineJot-Examples-Vol02/04-pulse/levels.csv) |
| [边线以内](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/CineJot-Examples-Vol02/05-court/v01/final.mp4) | 10 秒 · 横屏 | 对照[模拟轨迹](CineJot-Examples-Vol02/05-court/trajectory.csv)，看同一落点的两个视角 |

车站和角色采用虚构设定。网球片使用模拟数据，未做真实赛事判定。

---

当前候选版 **v1.4.0-rc.1** · [文件校验值](downloads/SHA256SUMS.txt) · [复核与打包](docs/checks.md) · [案例实测结果](CineJot-Examples-Vol02/qa/REPORT.md)

本仓库尚未指定开源许可证。
