#!/usr/bin/env python3
"""Sample local video into a NEW directory. Report output PTS in ms from container start."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

from media_inspect import INPUT_OPTIONS, capabilities, inspect, run


def timecode(ms):
    seconds, millis = divmod(ms, 1000)
    minutes, secs = divmod(seconds, 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours:02d}:{mins:02d}:{secs:02d}.{millis:03d}"


def write_contact_sheet(folder, frames, limited):
    # Only generated numeric names and times appear in HTML, never source paths or tags.
    note = "已达到采样上限，请核对是否需要补采。" if limited else "仅显示采样画面。"
    with (folder / "index.html").open("x", encoding="utf-8") as page:
        page.write("""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CineJot · 帧索引</title>
<style>
*{box-sizing:border-box}
body{margin:auto;max-width:1560px;padding:clamp(16px,4vw,56px);background:#141616;
color:#f2f3ee;font:15px/1.6 system-ui,sans-serif}
header{border-bottom:1px solid #505352;margin-bottom:24px}
h1{margin:0;font-size:24px}small{color:#badd91;letter-spacing:2px}
p,span{color:#bdc3bf}
main{display:grid;gap:26px 16px;grid-template-columns:repeat(auto-fill,minmax(min(100%,274px),1fr))}
a{display:block;color:inherit;text-decoration:none;break-inside:avoid}
a:hover,a:focus-visible{outline:2px solid #badd91;outline-offset:4px}
img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain;background:#090a0a}
div{display:flex;justify-content:space-between;margin-top:8px;font:15px ui-monospace,monospace}
@media print{body{padding:0;background:white}body,p,small,span{color:black}main{grid-template-columns:repeat(3,1fr)}}
</style>
<header><small>CINEJOT / ASTRA STUDIO</small><h1>采样帧索引</h1>
""")
        page.write(f"<p>{len(frames)} 张 · 时间相对容器起点，取整到毫秒。{note}点击查看单帧。</p></header><main>\n")
        for n, (pts, _) in enumerate(frames, 1):
            name = f"frame_{pts}.jpg"
            page.write(f'<a href="{name}"><img loading="lazy" src="{name}" alt="采样画面 {n}">'
                       f'<div>{timecode(pts)}<span>#{n:03d}</span></div></a>\n')
        page.write("</main></html>\n")


def sample(args):
    probe, status = inspect(args.input, timeout=args.timeout)
    if status:
        return probe, status
    video = probe["stream_indices"]["video"]
    if not video or (args.stream is not None and args.stream not in video):
        return {"status": "error", "error": "Requested video stream unavailable.", "video": video}, 2
    index = video[0] if args.stream is None else args.stream
    command = capabilities()["ffmpeg"]
    if not command:
        return {"status": "error", "error": "ffmpeg unavailable."}, 3
    # Relative output names keep '%' in parent paths away from the image2 pattern.
    folder = args.output.absolute()
    folder.mkdir(parents=True, exist_ok=False)
    filters = [f"trim=start={args.start:.6f}" + (f":end={args.end:.6f}" if args.end is not None else ""),
               f"select='isnan(prev_selected_t)+gte(t-prev_selected_t,{args.interval:.6f}-0.000001)'",
               "scale='if(gte(dar,1),640,max(2,round(640*dar)))':"
               "'if(gte(dar,1),max(2,round(640/dar)),640)',setsar=1"]
    result = {"status": "partial", "source": probe["file"], "stream_index": index,
              "output": str(folder), "container_start_seconds": probe["format"].get("start_time"),
              "start": args.start, "end": args.end, "interval": args.interval, "limit": args.limit,
              "basis": "Output PTS in ms, FFmpeg -copyts -start_at_zero. Sampled frames only."}
    check = run([str(Path(command).resolve()), "-v", "error", "-nostdin", "-n", "-xerror",
                 "-copyts", "-start_at_zero", "-ss", f"{args.start:.6f}", *INPUT_OPTIONS,
                 "-i", probe["file"], "-map", f"0:{index}", "-an", "-vf", ",".join(filters),
                 "-frames:v", str(args.limit), "-fps_mode", "passthrough", "-enc_time_base",
                 "1:1000", "-frame_pts", "1", "-q:v", "3", "frame_%d.jpg"], args.timeout, cwd=folder)
    if check["returncode"] != 0 or check["stderr"].strip():
        check.pop("stdout", None)
        return {**result, "error": check}, 5
    frames = sorted((int(p.stem[6:]), p) for p in folder.glob("frame_*.jpg"))
    if not frames:
        return {**result, "error": "No frames in requested range."}, 5
    for pts, path in frames:
        if (pts < 0 or pts < args.start * 1000 - 1 or not path.stat().st_size
                or (args.end is not None and pts > args.end * 1000 + 1)):
            return {**result, "error": "Invalid frame or timestamps. Check source PTS."}, 5
    with (folder / "frames.csv").open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["file", "timecode", "pts_ms"])
        for pts, path in frames:
            writer.writerow([path.name, timecode(pts), pts])
    limited = len(frames) >= args.limit
    write_contact_sheet(folder, frames, limited)
    result.update(status="ok", square_pixels=True, count=len(frames), first=timecode(frames[0][0]),
                  last=timecode(frames[-1][0]), limit_reached=limited, contact_sheet="index.html")
    with (folder / "sample.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
    return result, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="Must not exist")
    parser.add_argument("--stream", type=int, help="Absolute video stream index (default: first non-cover)")
    parser.add_argument("--start", type=float, default=0, help="Inclusive seconds")
    parser.add_argument("--end", type=float, help="Exclusive seconds")
    parser.add_argument("--interval", type=float, default=0.5, help="Minimum gap in seconds")
    parser.add_argument("--limit", type=int, default=60, help="Maximum frames, 1 to 1000")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    if not all(math.isfinite(t) for t in (args.start, args.interval, args.end or 0)):
        parser.error("times must be finite")
    if args.start < 0 or (args.end is not None and args.end <= args.start):
        parser.error("expected 0 <= start < end")
    if args.interval < 0.001 or args.timeout < 1 or not 1 <= args.limit <= 1000:
        parser.error("expected interval >= 0.001, timeout >= 1, 1 <= limit <= 1000")
    try:
        result, status = sample(args)
    except (OSError, RuntimeError, ValueError) as exc:
        result, status = {"status": "error", "error": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return status


if __name__ == "__main__":
    sys.exit(main())
