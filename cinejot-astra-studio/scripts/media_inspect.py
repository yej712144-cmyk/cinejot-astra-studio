#!/usr/bin/env python3
"""Inspect a local media file. Optional decode checks do not measure perceptual quality."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys


# Single-file media only. In particular, do not follow concat/HLS/DASH playlists.
FORMATS = (
    "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpeg,mpegts,mpegvideo,flv,asf,"
    "mxf,dv,ogg,flac,mp3,aac,wav,aiff,caf,ac3,eac3,dts,ape,wv,w64,amr,"
    "h264,hevc,av1,ivf,obu,gif,apng,mjpeg,webp_pipe,png_pipe,jpeg_pipe"
)
INPUT_OPTIONS = ["-protocol_whitelist", "file", "-format_whitelist", FORMATS]
ENTRIES = (
    "format:stream=index,codec_type,codec_name,profile,width,height,pix_fmt,field_order,"
    "r_frame_rate,avg_frame_rate,time_base,start_time,duration,nb_frames,sample_rate,"
    "channels,channel_layout,color_range,color_space,color_transfer,color_primaries,"
    "sample_aspect_ratio,display_aspect_ratio,bit_rate:"
    "stream_disposition=default,attached_pic,timed_thumbnails,still_image:"
    "stream_side_data=side_data_type,rotation,displaymatrix"
)


def run(command, timeout, cwd=None):
    try:
        proc = subprocess.run(command, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr[-4000:]}
    except subprocess.TimeoutExpired:
        return {"returncode": None, "error": "timeout"}
    except OSError as exc:
        return {"returncode": None, "error": str(exc)}


def capabilities():
    tools = {name: shutil.which(name) for name in ("ffprobe", "ffmpeg", "blender", "node", "npm", "python3")}
    suffix = ".exe" if os.name == "nt" else ""
    def exe(file):
        return str(file) if file.is_absolute() and file.is_file() and os.access(file, os.X_OK) else None
    root = os.environ.get("CINEJOT_FF_BIN")
    if root:
        for name in ("ffmpeg", "ffprobe"):
            tools[name] = exe(Path(root).expanduser() / (name + suffix))
    elif not (tools["ffmpeg"] or tools["ffprobe"]) and os.environ.get("CINEJOT_PATH_ONLY") != "1":
        dirs=[]
        if sys.platform == "darwin":
            dirs=["/opt/homebrew/bin","/usr/local/bin",
                  "/Applications/LibTV.app/Contents/Resources/media-runtime/bin"]
        if os.name == "nt":
            pf=Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            dirs=[pf/"ffmpeg/bin",Path("C:/ffmpeg/bin")]
        for d in dirs:
            pair={k:exe(Path(d)/(k+suffix)) for k in ("ffmpeg","ffprobe")}
            if all(pair.values()):
                tools.update(pair)
                break
    if os.environ.get("CINEJOT_BLENDER"):
        tools["blender"]=exe(Path(os.environ["CINEJOT_BLENDER"]).expanduser())
    elif not tools["blender"] and os.environ.get("CINEJOT_PATH_ONLY") != "1":
        if sys.platform=="darwin":
            tools["blender"]=exe(Path("/Applications/Blender.app/Contents/MacOS/Blender"))
        elif os.name=="nt":
            org=Path(os.environ.get("ProgramFiles","C:/Program Files"))/"Blender Foundation"
            tools["blender"]=next((exe(f) for f in sorted(org.glob("Blender */blender.exe"),reverse=True) if exe(f)),None)
    tools["python"]=sys.executable
    return tools


def inspect(path, decode=False, timeout=120):
    result = {"file": str(path), "status": "error", "perception": "unavailable",
              "decode_check": {"status": "not_run" if decode else "not_requested"},
              "note": "Technical checks only. Content, timing and quality require separate review."}
    try:
        if not path.is_file():
            raise ValueError("Input must be an existing local file.")
        path = path.resolve(strict=True)
        result.update(file=str(path), bytes=path.stat().st_size)
        if not result["bytes"]:
            raise ValueError("Empty file.")
    except (OSError, RuntimeError, ValueError) as exc:
        result["error"] = str(exc)
        return result, 2

    tools = capabilities()
    if not tools["ffprobe"]:
        result["error"] = "ffprobe unavailable; cannot verify metadata."
        return result, 3
    probe = run([tools["ffprobe"], "-v", "error", *INPUT_OPTIONS, "-show_entries",
                 ENTRIES, "-of", "json", str(path)], timeout)
    if probe["returncode"] != 0:
        probe.pop("stdout", None)
        result["probe_error"] = probe
        return result, 4
    try:
        data = json.loads(probe["stdout"])
        streams = data["streams"]
        if not isinstance(streams, list) or not isinstance(data["format"], dict):
            raise ValueError
        if any(not isinstance(s, dict) or not isinstance(s.get("index"), int)
               or not isinstance(s.get("disposition", {}), dict) for s in streams):
            raise ValueError
    except (ValueError, TypeError, KeyError):
        result["error"] = "Missing or invalid ffprobe JSON."
        return result, 4

    result["format"] = {k: v for k, v in data["format"].items() if k != "tags"}
    result["streams"] = streams
    result["perception"] = "metadata-only"
    video, audio, covers = [], [], []
    for stream in streams:
        kind = stream.get("codec_type")
        if kind == "video":
            flags = stream.get("disposition", {})
            still = any(flags.get(key) for key in ("attached_pic", "timed_thumbnails", "still_image"))
            (covers if still else video).append(stream["index"])
        elif kind == "audio":
            audio.append(stream["index"])
    result["stream_indices"] = {"video": video, "audio": audio, "artwork": covers}
    if not (audio or video):
        result["error"] = "No audio or non-cover video stream."
        return result, 4
    if probe["stderr"].strip():
        result["probe_error"] = {"stderr": probe["stderr"]}
    if decode:
        if not tools["ffmpeg"]:
            result["decode_check"] = {"status": "unavailable", "reason": "ffmpeg not found"}
            result["status"] = "partial"
            return result, 3
        maps = [arg for index in video + audio for arg in ("-map", f"0:{index}")]
        # Avoid quantising distinct VFR timestamps to the same null-muxer output tick.
        timing = ["-fps_mode:v", "passthrough", "-enc_time_base:v", "1:1000000"] if video else []
        check = run([tools["ffmpeg"], "-nostdin", "-v", "error", "-xerror",
                     "-abort_on", "empty_output_stream", "-nostats", "-progress", "pipe:1",
                     *INPUT_OPTIONS, "-i", str(path), *maps, *timing, "-f", "null", "-"], timeout)
        progress = dict(line.split("=", 1) for line in check.pop("stdout", "").splitlines() if "=" in line)
        passed = check["returncode"] == 0 and not check["stderr"].strip()
        # Report FFmpeg's final output clock separately. It is not a per-stream duration.
        if passed and progress.get("progress") == "end":
            try:
                clock = int(progress["out_time_us"]) / 1_000_000
                check["output_time_seconds"] = clock
                duration = float(result["format"]["duration"])
                if math.isfinite(duration):
                    check["duration_delta_ms"] = round((clock - duration) * 1000, 3)
            except (KeyError, ValueError, TypeError, OverflowError):
                pass  # Some formats and older tools do not report both timings.
        result["decode_check"] = {"status": "passed" if passed else "failed_or_incomplete", **check}
        if not passed:
            result["status"] = "partial"
            return result, 5
    if "probe_error" in result:
        result["status"] = "partial"
        return result, 4
    result["status"] = "ok"
    return result, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--capabilities", action="store_true")
    parser.add_argument("--decode-check", action="store_true")
    parser.add_argument("--timeout", type=int, default=120, help="Seconds per subprocess")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if args.capabilities:
        if args.input is not None or args.decode_check:
            parser.error("--capabilities cannot inspect a file")
        print(json.dumps({"tools": capabilities(), "native_perception": "unknown; verify host separately"},
                         ensure_ascii=False, indent=2))
        return 0
    if args.input is None:
        parser.error("provide an input file or --capabilities")
    result, status = inspect(args.input, args.decode_check, args.timeout)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return status


if __name__ == "__main__":
    sys.exit(main())
