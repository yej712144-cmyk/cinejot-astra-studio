# 本地工具与时间码

先匹配宿主已有能力和用户工程。无需为纯策划配置工具。工具能否执行、是否有媒体访问权限、能否实际看或听，分别确认。命令示例从项目目录运行，先将 `SKILL_DIR` 设为本技能的实际绝对路径。脚本使用 Python 3.9+。只做时间线与轨迹表格校验时无需第三方软件。

## 工具路径与依赖

在项目根目录运行，按实际位置调整路径。读入的其他项目用它自己的素材名和输出位置。示例只影响当前会话，不改系统配置。

macOS / Linux 示例

```bash
export SKILL_DIR="$PWD/.agents/skills/cinejot-astra-studio"
# 已在 PATH 里时跳过下一行
export CINEJOT_FF_BIN="/absolute/path/to/ffmpeg/bin"
python3 -B "$SKILL_DIR/scripts/doctor.py"
```

Windows PowerShell 示例

```powershell
$SKILL_DIR = Join-Path $HOME '.agents/skills/cinejot-astra-studio'
# 已在 PATH 里时跳过下一行
$env:CINEJOT_FF_BIN = 'C:/Tools/ffmpeg/bin'
py -3 -X utf8 -B "$SKILL_DIR/scripts/doctor.py"
```

- 如果设置了 CINEJOT_FF_BIN，ffmpeg 和 ffprobe 均在该绝对目录查找。确认两者存在且可信。配置错误时取消变量以恢复 PATH 查找。macOS / Linux 用 `unset CINEJOT_FF_BIN`，PowerShell 用 `Remove-Item Env:CINEJOT_FF_BIN`。不自动扫描下载目录。
- 环境自检的 missing_by_task 只列静态缺项。需安装额外依赖时，在获准的项目虚拟环境内只配置所需包。声音和扫描使用 `numpy`，合成使用 `numpy` 与 `opencv-python-headless`（已有 cv2 不重复安装），精确渲染使用 Python 包 `playwright` 和一个可启动的 Chromium 内核浏览器。无需 Node 服务。浏览器缺失时先试本机 Chrome 或 Edge。无安装授权时用现有能力或离线预览。
- Windows 使用 Python 启动器时将下文的 `python3` 替换为 `py -3 -X utf8`，在虚拟环境可用 `python -X utf8`。如果终端重定向改变了 CSV 或 JSON 编码，改为直接由调用程序保存标准输出的 UTF-8 字节。命令中带空格的路径请加引号。
- 如需处理中文，在目标机器抽查真实字体、字宽与标点。浏览器回退字体影响排版，跨系统交接时一并记录字体和渲染器。未验证字形前不用方框字样交片。

## 本地探测

```bash
python3 -B "$SKILL_DIR/scripts/media_inspect.py" --capabilities
python3 -B "$SKILL_DIR/scripts/media_inspect.py" "inputs/cut.mp4" --decode-check
```

- 第一个命令列出 PATH 或指定目录中的工具。命令存在时仍需看实际执行结果。有可信的自定义工具目录时，可仅为本次命令设置 `PATH="/path/to/bin:$PATH"`。不要由模型名称推断能力。
- 第二个命令用 FFprobe 读元数据，去掉 `--decode-check` 即不做整段解码。检查 `stream_indices` 中的 video、audio 和 artwork。封面单列，视频流也可能是单帧。核对旋转信息、显示比例、各流起点和时长，不把编码宽高等同显示方向。平均帧率不足以判定恒定帧率。
- 可选解码用 FFmpeg 读取所有非封面视频和音频流。每个子进程默认 120 秒，可用 `--timeout 300` 调整。退出码 0 仅说明请求的技术检查完成，2 为参数或文件问题，3 为缺工具，4 为探测异常，5 为解码异常或不完整。超时、工具选项不兼容和损坏须分别判断。单看 `status` 无法证明音轨存在、时长正确或内容达标。
- 核验时长时对照容器声明和解码时间。`decode_check.output_time_seconds` 为 [FFmpeg 进度](https://ffmpeg.org/ffmpeg.html) 的最终输出时钟，`duration_delta_ms` 是它减去容器声明时长的差值。两者只作复查线索，缺字段表示无法取得。偏移、音频填充等都可能造成差异。超出约定容差或发现样本晚于片尾时，逐流查首尾帧 PTS、末帧持续时间和播放器结果，报告分歧，不能只采信一个数字。
- 媒体脚本仅用于常见单文件格式，限制本地协议和解复用器，不接收网址和播放列表。特殊格式可换用宿主可信工具。对不可信输入在隔离环境处理。报告外发前去除私有路径和敏感信息。

## 按时间采样

```bash
python3 -B "$SKILL_DIR/scripts/sample_frames.py" "inputs/cut.mp4" "out/overview" --interval 0.5 --limit 60
python3 -B "$SKILL_DIR/scripts/sample_frames.py" "inputs/cut.mp4" "out/detail" --start 3 --end 4 --interval 0.02
```

需要 FFprobe 和支持 `-fps_mode` 的 FFmpeg。仅写新目录，使用第一条非封面视频流，或用 `--stream` 指定绝对流索引。参数均为秒，区间左闭右开。按源帧选择，下一个样本与上一个至少相隔指定间隔，实际采样可能更稀。默认上限 60 张，可调至 1000 张。

先检查退出码、`sample.json` 的首末时间和 `limit_reached`。达到上限时分段补采或扩大间隔。失败目录可能含部分图片，换新目录重试。打开同目录的 `index.html` 可离线浏览各帧与时间码，点击可查看单帧。图片和页面须保留在同一目录。实际查看 JPEG 后才可引用 `frames.csv` 中的样本。按显示比例转换为方形像素、长边 640 像素的预览仅供定位，精细文字、色彩和坐标回到原分辨率验证。

`pts_ms` 是 FFmpeg 按容器起点归零后的输出帧时间，取整到毫秒。它保留音视频相对起点，和源文件的绝对 PTS 可能不同。遇到时间戳跳变、编辑列表、可变帧率或逐帧对齐要求，用原流时间戳交叉验证。不能用图片序号乘采样间隔倒推。稀疏样本不能排除闪帧或短镜头。

## 分镜和声音事件

```bash
python3 -B "$SKILL_DIR/scripts/check_timeline.py" --storyboard out/storyboard.csv --audio-cues out/audio-cues.csv --start 0 --end 12 --analysis
```

- 可单查其中一表，只需 Python。UTF-8 CSV 使用[分镜](../assets/storyboard.csv)或[声音事件](../assets/audio-cues.csv)表头，文本中的逗号用 CSV 引号包裹。两表共用时间原点，时间码为 `HH:MM:SS.mmm`。命令行起止可用秒数或同格式时间码。片段 8–12 秒写 `--start 8 --end 12`，终点为绝对位置。
- 主画面按播放顺序连续分段，每个镜头用唯一 ID。叠化交界统一选中点并在 transition 写实际范围。duration_seconds 等于显示时间码之差。多层声音事件可重叠，瞬时事件允许起止相同，终点处不再起新事件。
- 对完整拉片加 `--analysis` 检查 evidence 非空和 confidence 枚举。计划表省略该选项。无法观察的区间如实标记，只检查已覆盖的连续段，不为了通过校验填造镜头。使用已核实的目标终点。省略 `--end` 时无法检查漏尾，若分镜有效仅用末镜终点约束声音。
- 退出码 0 表示结构与时间检查通过，1 表示文件或表格问题，2 为命令参数错误。按 JSON 中的文件和行号定位。程序不判定证据真伪或实际同步。

## 能力不足时

| 任务 | 可执行的替代交付 |
|---|---|
| 无原生视频或音频感知 | 看过采样帧可报告静态观察，测过波形可报告信号事件，只有元数据则只报技术信息。音画分别标记 native / sampled / metadata-only / unavailable，已确认无对应流用 N/A |
| 动效或动画缺渲染器 | 用现有工程或可运行的 SVG、Canvas 等预演，缺三维环境时交付场景脚本和未验证项。保留目标工程类型 |
| 缺少跟踪或声音工具 | 给可核实的手工锚点、事件表或处理方案，标记估计。没有数据就保留空缺 |
| 编码或渲染失败 | 先核对工具版本、编码器、字体、资源路径和日志。可用时保留无损中间帧或工程，区分预览、最终输出和未运行代码 |

## 逐帧与声画检查

以下为可选工具。以实际技能目录设置 SKILL_DIR，先在项目中新建 out 目录，使用未占用的输出名。扫描与频带分析需要 NumPy、FFmpeg、FFprobe，其余校表工具只需 Python。脚本不安装依赖。

```bash
python3 -B "$SKILL_DIR/scripts/review_scan.py" "inputs/cut.mp4" --start 0 --end 30 > out/scan.json
python3 -B "$SKILL_DIR/scripts/audio_map.py" "inputs/cut.mp4" --seconds 30 --window-ms 20 > out/energy.csv
python3 -B "$SKILL_DIR/scripts/check_evidence.py" --sync out/sync-pairs.csv
python3 -B "$SKILL_DIR/scripts/check_evidence.py" --tracks out/tracks.csv --dense --size 1920 1080
```

- **逐帧筛查**　按真实输出时间戳和解码顺序分析 96×54 的帧，检测大幅局部变化、孤立异常、白闪、黑帧或近静止。index 从本次窗口的 0 开始，last_index 包含末帧。time_s 相对容器起点。hold 默认至少 6 帧，可用 `--hold` 调整。默认最多 3000 帧，`--limit` 上限 6000。达到截断条件时返回 6 和 partial，须分段续查，衔接处保留足够重叠并按时间去重。高速摇摄、渐变、创意闪白和静态字幕可能误报或漏报。无候选也不能判为通过。需用原始分辨率和实际播放确认。
- **声音能量**　默认分析前 60 秒，最多前 300 秒。以容器起点为零，重采样至 24 kHz 双声道，正起点可能补静音，AAC 尾部可能含填充。以实际交付范围截取。报告各窗口线性 RMS 及低、中、高三段相对能量。分界为 250 Hz、2500 Hz。频带强弱需在同一窗长内比较。5 ms 窗适合短音初筛，低频判断改用较长窗。非响度计、乐器分类或自动节拍器。两种分析都可用 `--stream` 指定绝对流索引。
- **偏移核验**　[sync-pairs.csv](../assets/sync-pairs.csv) 的 start_time 为实测声音起点，visual_time 为实测画面起点，均用 HH:MM:SS.mmm。expected_offset_ms 为预期的声音减画面偏移，缺省 0。负数为声音提前。uncertainty_ms 填合并测量不确定度，留空即按输入值精确计算。误差区间跨容差边界返回 uncertain。至少一项超差或不确定时退出 1，输入异常为 2。首尾差值只提示可能漂移，不能自动归因。
- **轨迹校验**　适用左上角为原点的 pixel 或 normalized 框。只在逐帧交付时加 `--dense`，检查同一 ID 内部断行。像素尺寸用实际显示宽高。允许 tracked、manual、interpolated、occluded、lost。超出画布需要人工检查，刻意保留画外框时在报告说明。通过仅证明结构检查无异常。

## 动效预览和精确渲染

[离线预览](../assets/motion-library/index.html) 与 [交互脚本](../assets/motion-library/studio.js)、[绘图脚本](../assets/motion-library/kinetic.js) 放在同一目录。浏览器实时录制使用本机 MediaRecorder，可能得到 MP4 或 WebM，无声音。录制时留在前台。精确帧数、固定分辨率或音乐驱动请运行以下命令。先创建项目输出目录 out，输出文件须尚不存在。

```bash
python3 -B "$SKILL_DIR/scripts/render_library.py" out/demo.mp4
python3 -B "$SKILL_DIR/scripts/render_library.py" out/title.mp4 --params out/cinejot-type.json --long-edge 1920 --fps 24 --browser chrome
python3 -B "$SKILL_DIR/scripts/render_library.py" out/music.mp4 --params out/cinejot-type.json --aspect 9:16 --music inputs/music.wav
python3 -B "$SKILL_DIR/scripts/media_inspect.py" out/music.mp4 --decode-check
```

- 默认 1280×720、30 fps，H.264/yuv420p，无音轨，五段各 3 秒。加 `--gallery` 导出全部 24 段，共 72 秒，和 `--params` 互斥。2.4:1 的短边取最近的偶数像素。内置示例在场景间直接切换。要改代码时，复制整个技能到项目副本并运行副本内脚本，保留 scripts 和 assets 相对位置。
- 使用一份参数文件只渲染该实例。标题 1–48 个 UTF-16 单元，副标题最多 60 个，同步字号系数 fontScale 为 0.75–1.25、步长 0.05，颜色为 #RRGGBB，目标值为 0–100 整数。时长 0.5–30 秒、延迟 0–10 秒，均以 0.1 秒为步长。总帧数按时长加延迟乘帧率四舍到最近整数，恰好半帧时取偶数。延迟期保留底色。
- 画幅沿用参数文件，旧文件缺省为 16:9。可用 `--aspect` 覆盖为 16:9、9:16、1:1、4:5 或 2.4:1。`--long-edge` 接受 640、960、1280、1920，旧名 `--width` 也是长边。帧率可用 24、25、30、50、60。浏览器选项为 chromium、chrome、msedge，不指定时按此顺序尝试。
- 音乐文件必须有一条音轨，起点和素材对齐，长度覆盖完整输出，建议用已裁好的 WAV。过长按输出时间截取，过短则停止。20 ms 窗口测得的低、中、高频能量经平滑后驱动形状、光感与粒子。原速编码为 AAC，不做自动混音或复杂节拍编排。需要按段落设计时转到[声音设计](audio-director.md)。
- 报找不到浏览器时尝试已有通道。缺 libx264 或 AAC 时换兼容工具。渲染中断后检查并保留已有内容，用新文件名重试。核对导出文件的流、时长、帧数，再实际观看和试听。

## 用已核实的轨迹生成预览

```bash
python3 -B "$SKILL_DIR/scripts/overlay_tracks.py" inputs/sport.mp4 out/tracks.csv out/marked.mp4 --id A --cuts 54 --trail 10
```

用[轨迹模板](../assets/tracks.csv)记录单目标或多目标，本命令按 ID 选择一个。切点用逗号分隔的从零计数的新镜头首帧，无切点就省略。轨迹长度 0–120 个点，0 只画角标。只画 tracked 或 manual，跳过遮挡、丢失、插值或缺行并清空路径。脚本读取已有轨迹，识别与核实对象见[追踪流程](vfx-director.md)。

适用于时钟从零开始、已正向显示、方形像素、常见 8 位 SDR、恒定帧率的单视频流短片。宽高均为偶数且各不超过 4096，帧率不超过 120。输出视频重编码为 H.264/yuv420p，原音轨直接复制，音频编码须能封装为 MP4。其他流和完整元数据不保证保留。对 VFR、旋转、HDR、专业色彩或多层合成优先使用能保留相应信息的工程。不要强行按平均帧率套用坐标。

## 从实测到工程

```bash
python3 -B "$SKILL_DIR/scripts/doctor.py" --smoke
python3 -B "$SKILL_DIR/scripts/breakdown.py" inputs/cut.mp4 --seconds 60 --limit 3000
python3 -B "$SKILL_DIR/scripts/follow.py" inputs/sport.mp4 out/track.csv --anchor 0,52,103,49,49 --anchor 38,356,103,49,49 --cuts 54 --anchor 54,526,200,49,49 --threshold 0.99
python3 -B "$SKILL_DIR/scripts/check_evidence.py" --tracks out/track.csv --dense --size 640 360
python3 -B "$SKILL_DIR/scripts/overlay_tracks.py" inputs/sport.mp4 out/track.csv out/hud.mp4 --id A --cuts 54 --hud "UNIT 01"
```

自检的 smoke 项会在临时目录编码小样、启动本地浏览器、检查 Blender 版本。逐项查看布尔值，空结果也需核查。可设置 CINEJOT_BLENDER 指向程序绝对路径。FFmpeg 一对工具优先用 CINEJOT_FF_BIN，再按 PATH 或本地常用安装位置查找。设置 CINEJOT_PATH_ONLY=1 可禁用常用目录回退。

[初筛](../scripts/breakdown.py)返回带时间的 JSON。可限定 `--mode video` 或 `--mode audio`。视频在低分辨率下估计切点、色板与变化，边缘重心是归一化坐标。声音以 20 ms 窗口计算瞬态与频带，2 秒分组。BPM 可能倍频或半频。空值表示无可靠估计或无可用测量。退出码 6 表示区间未覆盖全片，配对前核实流起点及事件身份。更长片段用 review_scan 分段核验。

[跟踪](../scripts/follow.py)的例子对应测试片，实际输入用原始像素系，依次给出从零开始的帧号、左上角 x 和 y、宽、高。框至少 8×8，尽量包括纹理和边缘。切点重置，丢失、换向或再出现时手动补锚。相关系数仅用于筛选，明显缩放、旋转或形变要另选方法。标签最多 20 个可打印 ASCII 字符，中文标注另做排版层。导出前复核遮挡、画面边界与字幕。

口播、混音、批注、三维工程及导出命令见[工程格式](project-format.md)。
