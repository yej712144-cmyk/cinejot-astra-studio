# 交给下一位剪辑师的工程

一个目录放一份 `project.json`、它引用的本地素材和分版本输出。动效工作台保存的 JSON 只描述一个动效。先用 [render_library.py](../scripts/render_library.py) 渲染动效，再把 MP4 编入下面的剪辑工程。所有命令从工程目录运行，SKILL_DIR 取技能目录绝对路径。Windows 用 PowerShell，命令里的 python3 换为 py -3 -X utf8。

## 最小实例

提供不少于 2 秒的有声 talk.mp4 和不少于 1 秒的 detail.mp4。第二句换画面，讲解音轨继续走。无声音需求时省略 audio。

```json
{
  "schema": 1, "name": "一秒之间", "version": "v01", "style": "voice",
  "size": [1080, 1920], "fps": 30, "burn": true, "declick": true,
  "locked": "原声顺序",
  "assets": {"main": "talk.mp4", "b": "detail.mp4"},
  "shots": [
    {"id":"Q001","video":"main","audio":"main","frames":30,"caption":"仔细听。"},
    {"id":"Q002","video":"b","in":0,"audio":"main","audio_in":1,"frames":30,"caption":"钟响了。","note":"改为特写"}
  ]
}
```

- assets 用唯一键映射工程内的相对文件名，子目录以 / 分隔。拒绝跨目录、外部链接和素材越界。输入一条目标视频流或一条目标音轨。多轨先拆出所需流。素材须为起点对齐的 SDR。偏移超过 20 ms 先处理，避免错误同步。
- size 为偶数像素宽高，各 240–4096。fps 可选 24、25、30、50、60。以整数帧数决定每段长度，左闭右开。in、audio_in 单位为秒，后者默认同 in。video 用中心填充裁切，偏心主体或关键文字应先手动构图。脚本不改变原素材。最多 100 镜、300 秒，长片分段。
- style 是美术约定，取 folio、atelier、grid、atlas、cinema、voice 或旧版 tide。不会给素材自动套滤镜。locked 和 note 为人工复查依据。镜头 ID 跨版本保持不变。比较时 _start 表示时间线起始帧有变。
- 可加 `"music":"musicKey","music_gain":0.12,"sfx":[{"asset":"tickKey","at":1.25,"gain":0.35}]`，相应键先放入 assets。配乐覆盖全片，音效起点按新时间线秒数填写，片尾截断。增益 0–1。declick 为对白两端加 4 ms 淡化。最后试听并查响度，不把限幅当响度达标。
- 每镜一句，长句拆镜，先核对断句与速度。默认烧录，另交 SRT 和 ASS。可用 font 指定系统已安装的字体族名。渲染前将实际字符送入 libass，发现缺字会停止。缺少滤镜或字体时可经用户要求设 burn 为 false，保留外挂字幕。检查真实导出帧的字形与背景对比度。

## 从字幕到版本比较

```bash
python3 -B "$SKILL_DIR/scripts/rough_cut.py" talk.mp4 first.json --captions speech.srt --handles 0.10
python3 -B "$SKILL_DIR/scripts/project.py" first.json --render v01
python3 -B "$SKILL_DIR/scripts/rough_cut.py" talk.mp4 project.json --captions speech.srt --handles 0.10 --drop 3
# 编辑 project.json，把 version 改成 v02，核对第 3 句确实应删，按需替换画面
python3 -B "$SKILL_DIR/scripts/project.py" project.json --compare first.json --render v02
```

[rough_cut.py](../scripts/rough_cut.py) 支持 UTF-8 的 SRT 和 WebVTT。保留句首句尾的空隙，过近时从间隔中点分配。无字幕的区域会被剪掉，要保留反应镜头或音效先在时间线上标出。--drop 从 1 计数，按字幕出现顺序删整句，仅在确认重录等删句依据后使用。默认竖版 1080×1920、30 fps，可用 --size 宽 高 和 --fps 改。只有音频时需等长 --visual。替换视频前先把原 in 另存为 audio_in。字幕时长不代表人声真实边界，要复听。

已装 faster-whisper 且有本地模型目录时，用 `--local-model "模型目录"` 替换 --captions 参数。当前为 CPU 中文草稿。缺模型先接收已有字幕，下载前说明来源、大小与用途并取得授权。未测试模型时明确告知。转写草稿需核对人名、单位、专名、否定词和每句起止。

[project.py](../scripts/project.py) 不加 --render 只查工程。指定新目录才会写入成片、剪辑决定表、滤镜、探测报告及适用的字幕。比较基于工程字段和镜头编号，文件内容变动需另查哈希。最终检查 final.mp4 和 media.json。rendering.mp4 是未验收的中间文件。重试换新目录。仅审片时不渲染。

## 从脚本到三维镜头

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$SKILL_DIR/scripts/watch_scene.py" -- new-watch.blend
blender -b --factory-startup --disable-autoexec new-watch.blend -o "//preview/O_" -f 1,216,300,456
blender -b --factory-startup --disable-autoexec new-watch.blend -o "//frames/O_" -s 1 -e 480 -a
```

[watch_scene.py](../scripts/watch_scene.py) 新建独立工程，使用 Blender 内置 Python。首次先看四帧的构图、反射和层间距。完整渲染得到 24 fps 透明 PNG 序列，帧号从 1 开始。先在合成器铺背景再包装，透明需求另交原帧。示例表现概念模型，齿轮位置不构成工程图纸。套件中的 watch/finish.py 可生成横版包装。仅安装核心技能时可用现有合成器或自行创建背景。
