# 五种拍法 · CineJot 案例集 02

完整解压后打开 [试映室](index.html)，或直接看 [30 秒合辑](30s.mp4)。播放不需要安装 Python、Blender 或 CineJot。每支单片下方有一条换题材的提示词，适合带着自己的素材继续创作。

| 可直接播放 | 形式 | 可以先改哪里 |
|---|---|---|
| [海湾七号站](01-bay/v01/final.mp4) | 10 秒 · 横屏 · 24 fps | 在 [三维工程](01-bay/Bay07.blend) 改站牌、车身材料或相机运动，查看第 1、85、163 帧 |
| [接住一颗星](02-flight/v01/final.mp4) | 12 秒 · 横屏 · 24 fps | [角色源码](code/flight.py) 里的爪尖位置、星星抛物线与眨眼时机 |
| [野签](03-note/v01/final.mp4) | 9 秒 · 竖屏 · 30 fps | [界面源码](code/note.py) 中的花笺插画、展开、收藏和切页 |
| [相位花园](04-pulse/v01/final.mp4) | 12 秒 · 方形 · 24 fps | 替换 WAV，比较 [频带能量](04-pulse/bands.csv) 和 [逐帧参数](04-pulse/levels.csv) |
| [边线以内](05-court/v01/final.mp4) | 10 秒 · 横屏 · 30 fps | 查看 [模拟轨迹](05-court/trajectory.csv)，从同一组坐标计算两种视角 |

车站和角色为虚构设定。《野签》是概念界面演示。《边线以内》用程序模拟运动，球心到单打边线外沿的 18 厘米是场景设定，不能用来裁判真实比赛。所有音轨均由 [配乐脚本](code/scores.py) 生成，无对白。

## 从一个修改开始

**只想剪片**　把各片目录中的 `picture.mp4` 清晰画面和 `score.wav` 立体声原声放进剪辑软件，两轨从零对齐。按 `storyboard.csv` 查看镜头或动作段，按 `cues.csv` 找声音起点。原声已混好，单个音效可在配乐脚本中修改。合辑的入点和时长在 [剪辑脚本](code/reel.py) 的 `mix` 中。

**交给 CineJot 改片**　把解压目录和目标单片交给助手，说明要改的动作和要锁住的部分。可以直接用下面这段话。

> 请修改《接住一颗星》的副本。保持 12 秒、构图和接住星星的时间不变，把抛出后的轨迹改成更高的弧线。先检查爪尖和星星在离手时是否连续，再导出新片，附上离手前后各三帧的对照和声音同步检查。

**只换混音**　复制单片文件夹，在副本的 `project.json` 中改 `music_gain`，用随包的 CineJot 引擎另存。例如在解压根目录执行下列命令。将首个路径换成自己的副本路径，输出目录必须是新目录。

```sh
python3 -B code/engine/project.py 02-flight/project.json --render 02-flight/v02
```

## 重新生成画面

命令在解压根目录执行。Windows 可将 `python3` 换成 `py -3`。渲染需要 Python 3.9 或更高、FFmpeg 和 FFprobe，FFmpeg 需有 libx264 与 AAC。两者可放在 PATH 中，也可将环境变量 `CINEJOT_FF_BIN` 指向包含两者的绝对目录。只用现成画面重新混音不需要图形库。

重绘二维画面请在自己的 Python 环境里准备 NumPy、Pillow，粒子还要 OpenCV。可参考 `python3 -m pip install -r requirements.txt`。中文界面和合辑需支持中英文的字体，见 [字体映射](code/draw.py)。缺字时可把 `CJ_FONT_ZH`、`CJ_FONT_BOLD`、`CJ_FONT_SONG` 等环境变量设为本机字体文件路径。字体文件不随包分发。

```sh
python3 -B code/make.py flight --proof --out work/cat-stills
python3 -B code/make.py flight --synth --out work/cat
python3 -B code/make.py note --out work/app
python3 -B code/make.py pulse --music 02-flight/score.wav --out work/new-music
python3 -B code/make.py court --out work/replay
python3 -B code/reel.py work/my-reel.mp4
```

- `--proof` 适用于四支二维片，快速生成六帧预览。正式渲染结果在新目录的 `v01/final.mp4`。每次改用新目录，避免覆盖前一版。
- 默认沿用现有 WAV。改了 `scores.py` 后用 `--synth` 重新生成声音。音乐片用 `--music` 替换本地 WAV，取开头 12 秒。每 10 毫秒统计三个频带，按每帧区间的峰值与衰减控制粒子。4 秒和 8 秒附近的段落切换沿用原编排。
- 合辑脚本读取五个编号目录下的 `v01/final.mp4`。要把新片放入合辑，在工程副本里替换相应源片，或在 `reel.py` 中改输入路径。合辑保持原始比例，统一输出 1280 × 720、30 fps。
- 网球的原始坐标以球网中心为原点，单位为米。轨迹表按零起始帧编号。若调整落点，请同步调整测量标注、状态文字和相机范围，并核对 `code/verify.py` 中针对样片的断言。

### 海湾场景

不改三维内容时，`python3 -B code/make.py bay --out work/bay` 直接复用现有无声画面。需要重绘时，用 Blender 打开副本并修改，或基于代码生成新的场景。下面三行从建模一直做到成片，要求 `blender` 命令可用，且场景和渲染输出路径尚未使用。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P code/bay.py -- BayNew.blend
blender -b --factory-startup --disable-autoexec BayNew.blend -o //frames/B_ -s 1 -e 240 -a
python3 -B code/make.py bay --frames frames --out work/new-bay
```

已在 Blender 中手动编辑的场景可从第二行开始，替换文件名。需要完整的 `B_0001.png` 到 `B_0240.png`。本包在 Mac 上使用 Cycles 和可选的 `code/metal.py` 以 4 个样本渲染。默认场景为 6 个样本，平台、字体、降噪器和编码器差异可能改变少量像素。

## 检查原始副本

[验收记录](qa/REPORT.md) 区分了自动发现的候选问题和看片结论。以下命令只读，第一条用标准库核对原包完整性，第二条还会完整解码五支短片和合辑。修改后请用未改动的副本核对原包。

```sh
python3 -B code/verify.py
python3 -B code/verify.py --media
```

工具集取自 CineJot Astra Studio 1.4.0-rc.1。此案例集独立使用，无需替换已有技能。
