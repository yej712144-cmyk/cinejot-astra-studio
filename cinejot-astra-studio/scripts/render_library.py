#!/usr/bin/env python3
"""Render the built-in five-scene study, or one locally saved component JSON, as MP4. Optional local music drives three motion layers."""
import argparse
import base64
import csv
import math
import re
import json
from pathlib import Path
from media_inspect import capabilities, INPUT_OPTIONS, inspect
import subprocess
import sys


def motion_levels(path, frames, fps):
    """Map three measured bands to smoothed frame envelopes, with an absolute silence floor."""
    data, code = inspect(path)
    if code or len(data["stream_indices"]["audio"]) != 1:
        raise ValueError("Expected a readable local file with one audio stream")
    stream = next(s for s in data["streams"] if s["codec_type"] == "audio")
    if abs(float(stream.get("start_time",0))-float(data["format"].get("start_time",0))) > .04:
        raise ValueError("Trim audio to a common zero origin before rendering")
    if float(stream.get("duration",data["format"].get("duration",0)))+0.001 < frames/fps:
        raise ValueError("Choose music covering the entire clip including delay")
    command = [sys.executable,"-B",str(Path(__file__).with_name("audio_map.py")),str(path),
               "--seconds",str(math.ceil(frames/fps)), "--window-ms","20"]
    task = subprocess.run(command, capture_output=True, text=True, timeout=150)
    if task.returncode:
        raise ValueError(task.stderr[-500:])
    rows = list(csv.DictReader(task.stdout.splitlines()))
    if sum(int(r["samples_per_channel"]) for r in rows)/24000+.001 < frames/fps:
        raise ValueError("Audio ended before the requested duration")
    output = [[] for _ in range(frames)]
    for name,decay in [("low_power",.19),("mid_power",.26),("high_power",.08)]:
        values = [math.sqrt(float(r[name])) for r in rows]
        scale = max(.002, sorted(values)[int(.97*(len(values)-1))])
        prev = 0
        for i,row in enumerate(output):
            j=i*50//fps
            k=max(j+1, (i+1)*50//fps)
            peak=max(values[j:k],default=0)
            prev=max(min(1,peak/scale),prev*math.exp(-1/(fps*decay)))
            row.append(round(prev,5))
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="New .mp4 path")
    p.add_argument("--music", type=Path, help="Local single-track audio covering the clip")
    p.add_argument("--params", type=Path, help="JSON saved by the gallery")
    p.add_argument("--fps", type=int, choices=(24, 25, 30, 50, 60), default=30)
    p.add_argument("--long-edge", "--width", type=int, choices=(640, 960, 1280, 1920), default=1280)
    p.add_argument("--aspect", choices=("16:9", "9:16", "1:1", "4:5", "2.4:1"), help="Override saved aspect")
    p.add_argument("--browser", choices=("chromium", "chrome", "msedge"), default=None)
    p.add_argument("--gallery", action="store_true", help="Render all 24 components instead of the 5 legacy scenes")
    a = p.parse_args()
    if a.params and a.gallery:
        p.error("Choose one JSON file or --gallery")
    if a.output.suffix.lower() != ".mp4" or a.output.exists() or not a.output.parent.is_dir():
        p.error("Specify a new .mp4 in an existing directory")
    exe = capabilities()["ffmpeg"]
    if not exe:
        p.error("FFmpeg unavailable")
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError:
        p.error("Local Playwright with Chromium is required")
    lib = Path(__file__).resolve().parents[1] / "assets" / "motion-library"
    try:
        catalog = json.loads((lib/"manifest.json").read_text(encoding="utf-8"))
        entries = {c["id"]:c for c in catalog["components"]}
        ids = list(entries)
        clips = [{"id": name, "options": {}} for name in (ids if a.gallery else ids[:5])]
        if a.params:
            if a.params.stat().st_size > 32768:
                raise ValueError("Parameter file exceeds 32 KB")
            clips = [json.loads(a.params.read_text(encoding="utf-8-sig"))]
        for clip in clips:
            if not isinstance(clip, dict) or clip.get("id") not in ids or not isinstance(clip.get("options"), dict):
                raise ValueError("Expected a gallery id and options")
            opt = clip["options"]
            d, wait = opt.get("duration", 3), opt.get("delay", 0)
            if set(opt) - {"text","accent","value","duration","delay","subtitle","theme","fontScale"}:
                raise ValueError("Unsupported options")
            if "theme" in opt and opt["theme"] not in entries[clip["id"]]["parameters"]["theme"]["enum"]:
                raise ValueError("Unknown theme")
            size_factor = opt.get("fontScale",1)
            if type(size_factor) not in (int,float) or not .75<=size_factor<=1.25 or abs(size_factor*20-round(size_factor*20))>1e-6:
                raise ValueError("fontScale must be 0.75–1.25 in increments of 0.05")
            if "subtitle" in opt and (not isinstance(opt["subtitle"],str) or len(opt["subtitle"].encode("utf-16-le"))>120):
                raise ValueError("Subtitle exceeds 60 UTF-16 units")
            if not isinstance(opt.get("accent", "#ff8964"), str) or not re.fullmatch(r"#[a-fA-F0-9]{6}", opt.get("accent", "#ff8964")):
                raise ValueError("Use a six-digit hex color beginning with #")
            value = opt.get("value", 86)
            if type(value) not in (int,float) or not 0 <= value <= 100 or int(value) != value:
                raise ValueError("Use an integer value from 0 to 100")
            if "text" in opt and (not isinstance(opt["text"], str) or not opt["text"].strip() or len(opt["text"].encode("utf-16-le")) > 96):
                raise ValueError("Use 1 to 48 UTF-16 units")
            if type(d) not in (float,int) or type(wait) not in (float,int) or not (.5 <= d <= 30 and 0 <= wait <= 10) or any(abs(v*10 - round(v*10)) > 1e-6 for v in (d,wait)):
                raise ValueError("Check duration or delay")
            clip["frames"] = max(1, round((d+wait)*a.fps))
        aspect = a.aspect or clips[0].get("aspect", "16:9")
        if aspect not in ("16:9","9:16","1:1","4:5","2.4:1"):
            raise ValueError("Unsupported aspect")
        edge = a.long_edge
        size = {"16:9": [edge,edge*9//16], "9:16": [edge*9//16,edge], "1:1": [edge,edge],"4:5":[edge*4//5,edge],"2.4:1":[edge,2*round(edge/4.8)]}[aspect]
        count = sum(c["frames"] for c in clips)
        levels = motion_levels(a.music, count, a.fps) if a.music else [None]*count
        audio = [*INPUT_OPTIONS,"-i",str(a.music.resolve()),"-map","0:v","-map","1:a:0","-c:a","aac",
                 "-b:a","192k","-t",f"{count/a.fps:.9f}"] if a.music else ["-an"]
        with sync_playwright() as pw:
            for channel in ([a.browser] if a.browser else ["chromium","chrome","msedge"]):
                try:
                    browser = pw.chromium.launch(headless=True, **({} if channel=="chromium" else {"channel":channel}))
                    break
                except Error:
                    if a.browser or channel=="msedge":raise
            page = browser.new_page(offline=True)
            page.add_script_tag(content=(lib/"kinetic.js").read_text(encoding="utf-8"))
            page.evaluate("""([w,h])=>{window.stage=document.createElement('canvas');
                stage.width=w; stage.height=h}""", size)
            for clip in clips:
                page.evaluate("c=>CineJot.draw(stage,c.id,0,c.options)", clip)
            command = [exe, "-nostdin", "-v", "error", "-n", "-f", "image2pipe", "-framerate",
                       str(a.fps), "-vcodec", "png", "-i", "pipe:0", *audio, "-c:v", "libx264",
                       "-pix_fmt", "yuv420p", "-threads", "4", "-crf", "15", "-movflags",
                       "+faststart", str(a.output.absolute())]
            with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
                cursor = 0
                for clip in clips:
                    for i in range(clip["frames"]):
                        png = page.evaluate("""([clip,t,levels])=>{CineJot.draw(stage,clip.id,t,clip.options,levels);
                            return stage.toDataURL().split(',')[1]}""", [clip, i/a.fps, levels[cursor]])
                        cursor += 1
                        proc.stdin.write(base64.b64decode(png))
            browser.close()
            if proc.returncode:
                raise ValueError(f"FFmpeg exited with {proc.returncode}")
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError, subprocess.SubprocessError, Error) as exc:
        print(f"Render incomplete. Check any partial output. {exc}", file=sys.stderr)
        return 1
    print(json.dumps(dict(file=str(a.output), size=size, frames=sum(c["frames"] for c in clips), fps=a.fps)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
