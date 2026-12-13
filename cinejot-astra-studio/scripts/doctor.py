#!/usr/bin/env python3
"""Offline diagnostics for CineJot. Does not install or change anything."""
from importlib.util import find_spec
import json
import argparse
from pathlib import Path
import tempfile
import os
import sys
from media_inspect import capabilities, run

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke",action="store_true",help="Probe an installed browser and encode/decode a short sample in a temporary folder")
    args=parser.parse_args()
    tools = capabilities()
    ff = tools["ffmpeg"]
    def listing(*flags):
        if not ff:
            return ""
        result = run([ff, "-hide_banner", *flags], 10)
        return result.get("stdout", "") if result["returncode"] == 0 else ""
    enc, filters = listing("-encoders"), listing("-filters")
    options = listing("-h", "full")
    probe = bool(tools["ffprobe"] and run([tools["ffprobe"], "-version"], 10)["returncode"] == 0)
    optional = {n: find_spec(n) is not None for n in ("numpy", "cv2", "playwright","PIL","faster_whisper")}
    checks = {"fps_mode": "-fps_mode" in options, "enc_time_base": "-enc_time_base" in options,
              "FFprobe": probe, "FFmpeg": bool(enc), "Python 3.9+": sys.version_info >= (3, 9),
              **optional, "libx264": "libx264 " in enc, "AAC": " aac " in enc, "JPEG": " mjpeg " in enc}
    for name in ("scale","select","trim","setsar","settb","showinfo","aresample","ass","amix","fps","concat","atrim","loudnorm","crop","overlay","adelay","alimiter","volume","afade","setpts","asetpts","format","aformat","anullsrc"):
        checks[name] = f" {name} " in filters
    needs = {"时间线和证据校验": [], "媒体探测": ["FFprobe"],
             "含视频解码检查": ["FFprobe","FFmpeg","fps_mode","enc_time_base"],
             "抽帧预览": ["fps_mode","enc_time_base","FFprobe","FFmpeg","JPEG","scale","select","trim","setsar"],
             "逐帧筛查": ["fps_mode","FFprobe","FFmpeg","numpy","scale","trim","settb","showinfo"],
             "声音分析": ["FFprobe","FFmpeg","numpy","aresample"],
             "动效导出": ["FFmpeg","libx264","playwright"],
             "配乐动效导出": ["FFmpeg","FFprobe","libx264","AAC","aresample","numpy","playwright"],
             "轨迹叠加": ["fps_mode","FFprobe","FFmpeg","libx264","cv2","numpy"]}
    checks["Blender"]=bool(tools["blender"])
    needs.update({"场景建模":["Blender"],"视频剪辑":["FFprobe","FFmpeg","libx264","AAC","scale","crop","fps","atrim","concat","amix","aresample","adelay","alimiter","volume","afade","setpts","asetpts","format","aformat","anullsrc","setsar","trim"],
                  "字幕烧录":["ass","settb","setpts"],"响度分析":["loudnorm"],"手选目标追踪":["FFmpeg","FFprobe","numpy","cv2"],"图像序列包装":["PIL","numpy","FFmpeg","libx264"]})
    smoke={}
    if args.smoke:
        if tools["blender"]:
            smoke["blender"]=run([tools["blender"],"--version"],15).get("stdout","").splitlines()[:1]
        if optional["playwright"]:
            from playwright.sync_api import sync_playwright, Error
            try:
                with sync_playwright() as pw:
                    for name in ("chromium","chrome","msedge"):
                        try:
                            b=pw.chromium.launch(headless=True,**({} if name=="chromium" else {"channel":name}))
                            page=b.new_page(offline=True)
                            page.goto((Path(__file__).resolve().parents[1]/"assets/motion-library/index.html").as_uri())
                            smoke[name]=page.evaluate("document.querySelectorAll('nav button').length===24")
                            b.close()
                        except Error:smoke[name]=False
            except (Error,OSError) as exc:smoke["browser_error"]=str(exc)[:170]
        if ff and probe:
            with tempfile.TemporaryDirectory() as t:
                path=str(Path(t)/"test.mp4")
                sample=Path(t)/"frame.rgb"
                sample.write_bytes(bytes([21,46,55])*160*90*5)
                encoded=run([ff,"-v","error","-nostdin","-f","rawvideo","-pixel_format","rgb24","-video_size","160x90","-framerate","25","-i",str(sample),"-c:v","libx264","-pix_fmt","yuv420p",path],20)
                from media_inspect import inspect
                smoke["h264"]=encoded["returncode"]==0 and inspect(Path(path),True)[1]==0
    missing = {k:[name for name in ["Python 3.9+"]+values if not checks[name]] for k,values in needs.items()}
    print(json.dumps({"tools": tools, "smoke":smoke, "CINEJOT_FF_BIN": os.environ.get("CINEJOT_FF_BIN"),
          "missing_by_task": missing, "checks":checks,
          "note":"空数组仅表示静态依赖检查通过。浏览器运行时、编解码选项、权限和实际媒体需另测。离线网页预览不需要 Python。"},
          ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
