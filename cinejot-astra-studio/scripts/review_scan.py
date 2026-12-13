#!/usr/bin/env python3
"""Flag possible cuts, interruptions, white flashes, black frames and holds for manual review."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from statistics import median

from media_inspect import INPUT_OPTIONS, capabilities, inspect

try:
    import numpy as np
except ImportError:
    np = None


def frames(args, probe, stream, executable):
    # Preserve presentation order and use FFmpeg's actual times, including a video start offset.
    trim = f"trim=start={args.start:.6f}"
    if args.end is not None:
        trim += f":end={args.end:.6f}"
    command = [executable, "-hide_banner", "-nostats", "-nostdin", "-xerror",
               "-copyts", "-start_at_zero", *INPUT_OPTIONS]
    if args.start:
        command.extend(["-ss", f"{args.start:.6f}"])
    command.extend(["-i", probe["file"], "-map", f"0:{stream}", "-an", "-vf",
                    trim + ",scale=96:54:flags=area,settb=expr=1/1000000,showinfo=checksum=0",
                    "-frames:v", str(args.limit + 1), "-threads", "1", "-fps_mode", "passthrough",
                    "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"])
    run = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL, timeout=args.timeout)
    if run.returncode:
        raise ValueError(run.stderr[-1600:].decode("utf-8", "replace"))
    data = np.frombuffer(run.stdout, np.uint8).reshape((-1, 54, 96, 3))
    # Filter pipelines may report extra frames due to lookahead. Compare to actual raw output.
    stamps = re.findall(rb"\[Parsed_showinfo_\d+ @ [^\]]+\]\s+n:\s*(\d+)\s+pts:\s*(-?\d+)", run.stderr)
    if not len(data):
        raise ValueError("No decoded frames in this interval.")
    if len(stamps) < len(data) or any(int(pair[0]) != i for i, pair in enumerate(stamps[:len(data)])):
        raise ValueError("Unable to align decoded frames and timestamps.")
    times = [int(pair[1]) for pair in stamps[:len(data)]]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("Non-increasing timestamps. Inspect the original stream.")
    return data[:args.limit], times[:args.limit], len(data) > args.limit


def diff(a, b):
    return float(np.abs(a.astype(np.int16) - b).mean())


def detect(images, times, hold):
    n = len(times)
    changes = [0.] + [diff(images[i], images[i-1]) for i in range(1, n)]
    white = [float((frame.min(axis=2) >= 220).mean()) for frame in images]
    black = [float((frame.max(axis=2) <= 18).mean()) for frame in images]
    events = []

    def mark(kind, i, last=None, **values):
        item = dict(kind=kind, index=i, time_s=times[i] / 1e6, **values)
        if last is not None:
            item.update(last_index=last, last_time_s=times[last] / 1e6)
        events.append(item)

    def runs(flags, length, kind):
        first = 0
        for i, yes in enumerate(flags+[False]):
            if yes:
                continue
            if i-first >= length:
                mark(kind, first-int(kind == "hold"), i-1)
            first = i+1

    runs([v > .985 for v in black], 1, "black")
    runs([False] + [v < .32 for v in changes[1:]], hold-1, "hold")
    ignore = set()
    for i in range(1, n-1):
        jump = min(changes[i], changes[i+1])
        if jump > 12 and diff(images[i-1], images[i+1]) < jump*.40:
            if black[i] <= .985:
                mark("one_frame_change", i)
            ignore.update((i, i+1))
        elif white[i] - max(white[i-1], white[i+1]) >= .004:
            mark("white_flash", i)
    for i in range(1, n):
        neighbors = changes[max(1, i-6):i] + changes[i+1:i+7]
        if i not in ignore and changes[i] > max(12., 3*median(neighbors or [0.])):
            mark("cut", i, mean_abs_change=round(changes[i], 3))
    return sorted(events, key=lambda e: e["index"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float)
    p.add_argument("--stream", type=int, help="Absolute stream index")
    p.add_argument("--limit", type=int, default=3000, help="Maximum of 6000 frames per window")
    p.add_argument("--hold", type=int, default=6, help="Minimum near-identical frames, at least 2")
    p.add_argument("--timeout", type=int, default=120)
    a = p.parse_args()
    if not math.isfinite(a.start) or a.start < 0 or (a.end is not None and
            (not math.isfinite(a.end) or a.end <= a.start)):
        p.error("expected finite 0 <= start < end")
    if not 1 <= a.limit <= 6000 or a.hold < 2 or a.timeout < 1:
        p.error("check limit, hold and timeout")
    tools = capabilities()
    if np is None or not tools["ffmpeg"]:
        print(json.dumps(dict(status="unavailable", error="Requires NumPy, FFmpeg and FFprobe.")))
        return 3
    result, code = inspect(a.input, timeout=a.timeout)
    if code:
        print(json.dumps(result, ensure_ascii=False))
        return code
    try:
        valid = result["stream_indices"]["video"]
        if not valid or (a.stream is not None and a.stream not in valid):
            raise ValueError("No matching non-cover video stream.")
        index = valid[0] if a.stream is None else a.stream
        images, times, limited = frames(a, result, index, tools["ffmpeg"])
        report = dict(status="partial" if limited else "ok", limit_reached=limited,
                      file=a.input.name, stream=index, frames=len(images),
                      first_time_s=times[0]/1e6, last_time_s=times[-1]/1e6,
                      note="Candidates only. Local zero-based indices, inclusive last index. Container-relative times. No listening or motion review.",
                      candidates=detect(images, times, a.hold))
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 6 if limited else 0
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(json.dumps(dict(status="error", error=str(exc)), ensure_ascii=False))
        return 5


if __name__ == "__main__":
    sys.exit(main())
