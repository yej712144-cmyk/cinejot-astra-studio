#!/usr/bin/env python3
"""Draw measured boxes and trails on short CFR SDR footage. Preserve original audio streams."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
from check_evidence import tracks
from media_inspect import capabilities, inspect, INPUT_OPTIONS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("tracks", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--id", required=True, help="Single object ID as stored in tracks.csv")
    p.add_argument("--cuts", default="", help="Comma-separated zero-based first frames of new shots")
    p.add_argument("--trail", type=int, default=10, help="Number of measured points, 0 to 120")
    p.add_argument("--hud",help="Short English or numeric label next to the target")
    a = p.parse_args()
    if a.hud and (not a.hud.isascii() or not a.hud.isprintable() or len(a.hud)>20):
        p.error("HUD label must be up to 20 printable ASCII characters")
    if a.output.exists() or a.output.suffix.lower() != ".mp4" or not 0 <= a.trail <= 120:
        p.error("Choose a new .mp4 file and a trail length between 0 and 120")
    try:
        import cv2
        import numpy as np
    except ImportError:
        p.error("OpenCV and NumPy are required")
    tools = capabilities()
    info, code = inspect(a.input)
    if code or not tools['ffmpeg'] or len(info['stream_indices']['video']) != 1:
        p.error("Check FFmpeg and FFprobe. Requires exactly one video stream")
    idx = info['stream_indices']['video'][0]
    stream = next(v for v in info['streams'] if v['index']==idx)
    if (stream.get("sample_aspect_ratio") not in (None,"1:1","0:1") or
            any(r.get("rotation") for r in stream.get("side_data_list",[])) or
            stream.get("color_transfer") in ("smpte2084","arib-std-b67") or
            stream.get("pix_fmt") not in ("yuv420p","yuv422p","yuv444p","yuvj420p","nv12") or
            abs(float(stream.get("start_time",0)))>.001 or
            abs(float(info["format"].get("start_time",0)))>.001):
        p.error("Requires upright, square-pixel, zero-origin 8-bit SDR footage")
    w,h=stream["width"],stream["height"]
    fps=Fraction(stream["avg_frame_rate"])
    if w%2 or h%2 or max(w,h)>4096 or not 0 < fps <=120:
        p.error("Check size and frame rate. Requires even dimensions up to 4096 and 0–120 fps")
    probe = subprocess.run([tools["ffprobe"],"-v","error",*INPUT_OPTIONS,"-select_streams",str(idx),
                "-show_entries","frame=best_effort_timestamp_time","-of","json",info["file"]],
                check=True,capture_output=True,timeout=120)
    times=[float(x["best_effort_timestamp_time"]) for x in json.loads(probe.stdout)["frames"]]
    if not times or any(abs(t-float(i/fps))>.0011 for i,t in enumerate(times)):
        p.error("Nonuniform or missing PTS. Use a timestamp-aware editor")
    cuts={int(n) for n in a.cuts.split(',') if n.strip()}
    if any(i<0 or i>=len(times) for i in cuts):
        p.error("Cut outside clip")
    a.dense=False
    a.size=(w,h)
    checked,status=tracks(a)
    if status:
        p.error(str(checked["issues"][:4]))
    with a.tracks.open(encoding="utf-8-sig",newline="") as f:
        records={int(r["frame_index"]):r for r in csv.DictReader(f) if r["object_id"].strip()==a.id}
    if not records or any(i>=len(times) or abs(times[i]-float(r['pts_seconds']))>.0011 for i,r in records.items()):
        p.error("No matching ID or tracks do not align to frame PTS")
    if not any(r["status"].strip() in ("tracked","manual") for r in records.values()):
        p.error("No measured boxes for this ID")
    read=[tools["ffmpeg"],"-v","error","-nostdin","-xerror",*INPUT_OPTIONS,"-i",info["file"],
          "-map",f"0:{idx}","-fps_mode","passthrough","-pix_fmt","bgr24","-f","rawvideo","pipe:1"]
    write=[tools["ffmpeg"],"-v","error","-nostdin","-n","-f","rawvideo","-video_size",f"{w}x{h}",
           "-framerate",str(fps),"-pix_fmt","bgr24","-i","pipe:0",*INPUT_OPTIONS,"-i",info["file"],
           "-map","0:v","-map","1:a?","-c:a","copy","-c:v","libx264","-threads","4","-crf","16",
           "-pix_fmt","yuv420p","-movflags","+faststart",str(a.output.absolute())]
    points=[]; drawn=0; right=True
    with subprocess.Popen(read,stdout=subprocess.PIPE) as source:
        try:
            with subprocess.Popen(write,stdin=subprocess.PIPE) as dest:
                for i in range(len(times)):
                    data=source.stdout.read(w*h*3)
                    if len(data)!=w*h*3:
                        raise ValueError("Incomplete frame")
                    r=records.get(i)
                    if i in cuts:
                        points.clear()
                    if not r or r["status"].strip() not in ("tracked","manual"):
                        points.clear()
                        dest.stdin.write(data)
                        continue
                    frame=np.frombuffer(data,dtype=np.uint8).reshape(h,w,3).copy()
                    x,y,bw,bh=(float(r[k]) for k in ("x","y","width","height"))
                    if r["coordinate_space"].strip()=="normalized":
                        x,y,bw,bh=x*w,y*h,bw*w,bh*h
                    color=(192,244,118)
                    size=max(1,round(w/640))
                    if a.trail:
                        points.append((round(x+bw/2),round(y+bh/2)))
                        points=points[-a.trail:]
                        trace=frame.copy()
                        if len(points)>1:
                            cv2.polylines(trace,[np.array(points,np.int32)],False,color,size,cv2.LINE_AA)
                            frame=cv2.addWeighted(frame,.45,trace,.55,0)
                    gap=4*size;arm=max(3,round(.22*min(bw,bh)))
                    for sx in [-1,1]:
                        for sy in [-1,1]:
                            dx=round(x+bw/2+sx*(bw/2+gap));dy=round(y+bh/2+sy*(bh/2+gap))
                            cv2.line(frame,(dx,dy),(dx-sx*arm,dy),color,2*size,cv2.LINE_AA)
                            cv2.line(frame,(dx,dy),(dx,dy-sy*arm),color,2*size,cv2.LINE_AA)
                    if a.hud:
                        # A margin and hysteresis prevent the callout from oscillating at center.
                        font=cv2.FONT_HERSHEY_SIMPLEX
                        scale=.48*size
                        tw,th=cv2.getTextSize(a.hud,font,scale,size)[0]
                        bw2,hh=tw+18*size,th+14*size
                        if x+bw+bw2+38*size>w:right=False
                        elif x<bw2+38*size:right=True
                        px=round(x+bw+gap if right else x-gap)
                        py=round(y+bh*.35)
                        left=px+26*size if right else px-26*size-bw2
                        top=max(6,min(h-hh-6,py-27*size-hh//2))
                        if left>=5 and left+bw2<=w-5 and top+hh<h:
                            cv2.line(frame,(px,py),(left if right else left+bw2,top+hh//2),color,size,cv2.LINE_AA)
                            cv2.rectangle(frame,(left,top),(left+bw2,top+hh),(36,32,9),-1)
                            cv2.putText(frame,a.hud,(left+9*size,top+hh-7*size),font,scale,color,size,cv2.LINE_AA)
                    drawn+=1
                    dest.stdin.write(frame.tobytes())
                if source.stdout.read(1):
                    raise ValueError("Unexpected additional frames")
        finally:
            source.stdout.close()
    if source.returncode or dest.returncode:
        raise ValueError("Incomplete render. Check audio codec compatibility and FFmpeg output")
    print(json.dumps({"file":str(a.output),"frames":len(times),"overlay_frames":drawn,
                      "cuts":sorted(cuts),"audio_streams_copied":len(info["stream_indices"]["audio"])}))


if __name__=="__main__":
    try:
        main()
    except (ValueError,ArithmeticError,KeyError,OSError,csv.Error,subprocess.SubprocessError) as exc:
        sys.exit(f"Overlay failed. Check any partial output. {exc}")
