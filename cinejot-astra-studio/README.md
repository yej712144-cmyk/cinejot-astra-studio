# CineJot Astra Studio · v1.4.0-rc.1

影像志PRO 的影像工作流技能。可从参考片拆镜头，从创意出分镜，制作动效、动画或追踪合成，按音乐剪辑，也能只审片不改动工程。六个专业模块按任务加载，共用一个调用名。

## 先看效果

解压后用浏览器打开[离线动效工作台](assets/motion-library/index.html)。用 24 个组件试做片头、数据图、产品标注、空间转场或口播包装。可选六个主题及原版潮汐，支持 16:9、9:16、1:1、4:5、2.4:1。用安全线检查字距，改错可以撤销。拖动时间轴，保存 PNG 或录制无声预览。录制结束再点击保存链接。点“保存参数 JSON”，下次打开页面用“导入参数”继续编辑。预览只用浏览器，不依赖网络或 Python。浏览器不支持录制时仍可导出图片和参数。

需要精确帧数或配乐时，把参数文件交给技能。可直接说“用 $cinejot-astra-studio 把这个参数文件做成 9:16 竖版 MP4，长边 1920，30 fps，检查导出文件并交给我”。命令见[渲染说明](references/tool-selection.md)。

## 选择工作方式

- 为团队复用素材时，先保存参数，再把对应 PNG 和 JSON 放在同一项目。不要依赖页面刷新后仍保留修改。
- 给 Codex 的例子可写“把我的采访按字幕剪成 30 秒左右。只去掉我标记的重录，保留否定词。第 4 句换成指定特写，声音不断。给我 MP4、字幕和改动记录。”详见[离线剪辑工程](references/project-format.md)。
- 这是候选版。已实测 macOS 本机工具与 Chromium、Chrome、Edge 桌面环境。Windows、Safari、Firefox、手机真机和本地模型识别还需分别验证。浏览器录制格式取决于浏览器。正式导出需本地运行环境。

## 安装与升级

解压后将完整的 `cinejot-astra-studio` 目录放到项目的 `.agents/skills/` 或个人的 `~/.agents/skills/` 下，二选一。Windows 个人目录可使用 `%USERPROFILE%\.agents\skills\`。升级时把旧目录备份到技能搜索路径之外，再放入新版本，避免同名副本或新旧脚本混用。

确认目录形如 `.agents/skills/cinejot-astra-studio/SKILL.md`。用 `$cinejot-astra-studio` 显式调用。如果未显示，检查目录层级和读取权限，再重启客户端。参见 [Codex 技能说明](https://developers.openai.com/codex/skills/)。

本版校验配对时间统一用“声音减画面”，正值为声音滞后。旧版采用相反方向时请转换带符号的设计偏移，不要修改实测时间。旧分镜和声音表仍可独立使用，只有检查配对时才需要额外列。

## 第一次使用

没有素材也可试用这条请求。

> 使用 $cinejot-astra-studio，给一盏折纸灯设计 6 秒、24 fps 的竖屏短片。只要分镜 CSV 和声音事件表，不渲染。卡点放在第 4 秒，检查两张表的时间范围。

有素材时，把下面的文件名换成实际路径。

> 使用 $cinejot-astra-studio，只审查 inputs/cut.mp4 前 12 秒。重点看字幕裁切和音画同步。按影响排序给出时间码、依据与改法，标出没有看过或听过的部分，不改原片。

[更多用法和样表](examples/quick-start.md) · [技能入口](SKILL.md) · [命令与故障排查](references/tool-selection.md)

## 可选的本地工具

| 脚本 | 用途 | 所需环境 |
|---|---|---|
| [镜头和声音初筛](scripts/breakdown.py) | 分段、色板、边缘重心、变化量、瞬态、节速候选、响度 | FFmpeg、FFprobe、NumPy |
| [辅助跟踪](scripts/follow.py) | 用人工锚框跟踪单个纹理目标 | FFmpeg、FFprobe、NumPy、OpenCV |
| [三维场景](scripts/watch_scene.py) | 后台创建可编辑场景，输出透明帧序列 | Blender 内置 Python，本次验证 5.2 |
| [粗剪](scripts/rough_cut.py) | 由 SRT/VTT 生成工程，可选已安装的本地 faster-whisper 模型 | FFprobe，导入字幕无需模型 |
| [剪辑与比版](scripts/project.py) | 剪接、替换画面、混音、字幕、变更对照、完整解码 | FFmpeg、FFprobe，烧录另需 ass 滤镜与中文字体 |
| [环境自检](scripts/doctor.py) | 按任务列出缺少的工具、滤镜和编码器 | Python 3.9+ |
| [分镜与声音表校验](scripts/check_timeline.py) | 检查镜头空隙、重叠、时长、编号、声音范围和分析证据字段 | Python 3.9+ |
| [媒体探测](scripts/media_inspect.py) | 探测视频、音频与封面流，可核对解码和容器时长 | Python 3.9+、FFprobe，解码另需 FFmpeg |
| [时间码抽帧](scripts/sample_frames.py) | 分段导出 JPEG、离线看图页、时间索引和采样记录 | Python 3.9+、FFprobe、支持 `-fps_mode` 的 FFmpeg |
| [逐帧筛查](scripts/review_scan.py) | 查疑似切点、闪帧、黑帧和停顿 | Python 3.9+、NumPy、FFmpeg、FFprobe |
| [声音分析](scripts/audio_map.py) | 导出短时 RMS 和三段频带能量 | Python 3.9+、NumPy、FFmpeg、FFprobe |
| [配对及轨迹核验](scripts/check_evidence.py) | 查偏移、误差、轨迹顺序、缺帧和越界 | Python 3.9+ |
| [动效渲染](scripts/render_library.py) | 将五段演示、24 段总览或一份参数导出为 MP4，可加本地音乐 | Python 3.9+、Playwright、Chromium / Chrome / Edge 三选一、含 libx264 的 FFmpeg。配乐另需 NumPy、FFprobe、AAC |
| [轨迹合成](scripts/overlay_tracks.py) | 将已确认的单目标轨迹叠加到短片，复制兼容原音轨 | Python 3.9+、NumPy、OpenCV、FFprobe、含 libx264 的 FFmpeg |

从解压后的技能目录运行以下命令即可自检。第一条应返回 `status: ok`，共 3 镜、2 条声音事件。第二条的 `missing_by_task` 按任务列出缺项，空数组表示静态检查通过。浏览器启动和实际素材还需试跑。

```bash
python3 -B scripts/check_timeline.py --storyboard examples/storyboard.csv --audio-cues examples/audio-cues.csv --end 6
python3 -B scripts/doctor.py
```

Windows 可将命令开头的 `python3` 换为 `py -3 -X utf8`。FFmpeg 不在 PATH 时，可为本次会话设置 `CINEJOT_FF_BIN`，指向同时包含 ffmpeg 和 ffprobe 的可信目录。配置示例与常见问题见[本地工具](references/tool-selection.md)。

仅使用需要的工具，不会自动安装依赖或下载模型。无命令行环境时仍可用宿主已有能力完成策划和可验证的分析。原生音视频感知、三维渲染、代码运行、可用编码器和素材许可取决于实际环境。包内包含模板与原创策划样例，不附带生成模型、成片素材库或软件许可。

品牌为影像志PRO · CineJot，授权条款由发布方决定。本包未另行指定开源许可证。
