# 体验包与下载校验

[返回首页](../README.md) · [下载体验包](https://raw.githubusercontent.com/yej712144-cmyk/cinejot-astra-studio/main/downloads/CineJot-Start-v1.4.0-rc.1.zip) · [查看校验值](../downloads/SHA256SUMS.txt)

## 本次实测

2026-12-13，在 macOS 上将 `v1.4.0-rc.1` 体验包解压到含中文和空格的目录，使用断网的无头 Chrome 和 Edge 验证。结果只覆盖下列环境与操作。

| 检查项 | 结果 |
| --- | --- |
| 文件一致性 | 独立安装包内 45 个文件与仓库中的技能目录逐字节一致，体验包复用同一组文件 |
| 合辑 | 体验版为 960 × 540、24 fps、720 帧，带 AAC 音轨，完整解码通过。原版保留在[完整工程](../CineJot-Examples-Vol02/README.md)中 |
| 布局与播放 | 两款浏览器各测 320、390、768、820、1024、1440 像素窗口宽度，页面无整体横向溢出。五个章节均可跳转 |
| 修改片头 | 三种风格均能改中英文主副标题、拖动时间轴、导出 PNG 和 JSON，并在完整工作台重新导入 |
| 图像核对 | 最后一次解压测试中，三种风格在 1.50 秒处的导出 PNG 与导入后工作台画面逐像素一致。不同设备的字体和抗锯齿可能带来细微差异 |
| 实际渲染 | 三份参数均通过本地 Chrome 与 FFmpeg 导出为 1280 × 720、24 fps、72 帧、3 秒无声 H.264 视频 |
| 第一次调用示例 | 附带的 3 镜分镜表与 2 条声音事件通过 6 秒时间线检查。样表是创作方案，未用它评估模型每次回答的质量 |

浏览器测试检查复制按钮是否给出反馈。浏览器不允许读写剪贴板时，网页会选中文字供手动复制。Windows、Linux、Safari、Firefox 和手机真机尚未验证。浏览器窗口宽度测试不能代替手机实测。

## 在完整仓库复核

所有命令从仓库根目录运行。需要 Python 3.9 或更高版本，Windows 可将 `python3` 换为 `py -3 -X utf8`。

```sh
python3 -B tools/kit.py
python3 -B CineJot-Examples-Vol02/code/verify.py
```

第一条核对下载文件、体验包与技能文件、入口链接、分镜与声音样表。第二条核对五个工程的文件校验值。两条基础检查只需 Python 标准库。已安装 FFmpeg 和 FFprobe 时，可追加完整解码。

```sh
python3 -B CineJot-Examples-Vol02/code/verify.py --media
```

有 Playwright 和相应桌面浏览器时，可测试体验页。`--root` 可指向完整仓库或解压得到的 `CineJot-Start`。使用 `--save` 将截图、PNG 和参数保存到一个新目录。

```sh
python3 -B tools/test_start.py --browser chrome --save checks-chrome
python3 -B tools/test_start.py --browser msedge --save checks-edge
```

下列命令使用上一条 Chrome 检查产生的参数渲染片头。需要 Playwright、Chrome 以及含 libx264 的 FFmpeg。输出文件名必须尚未使用。

```sh
python3 -B cinejot-astra-studio/scripts/render_library.py title.mp4 --params checks-chrome/type.json --fps 24 --long-edge 1280 --browser chrome
```

## 维护体验包

修改 `index.html` 或 `start/` 后，使用下列命令重建体验包和校验清单。需要在 PATH 中提供带 libx264 和 AAC 的 FFmpeg 与 FFprobe。此操作会替换体验 ZIP 和 `downloads/SHA256SUMS.txt`。原始合辑、独立安装包和单文件工作台保持原样。

```sh
python3 -B tools/kit.py --build
python3 -B tools/kit.py
```

如需更新技能，先准备版本对应的独立安装包与工作台。构建工具只收录安装包中经过比对的技能文件、体验页、样式、交互脚本、海报和合辑预览。
