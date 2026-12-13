#!/usr/bin/env python3
"""Print short-window RMS and relative band energy CSV for a local audio stream."""
import argparse
import csv
import subprocess
from pathlib import Path
import sys

from media_inspect import INPUT_OPTIONS, capabilities, inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--stream", type=int, help="Absolute audio stream index")
    p.add_argument("--seconds", type=int, default=60, help="Scan the first N seconds (1–300)")
    p.add_argument("--window-ms", type=int, choices=(5, 10, 20, 40), default=20)
    p.add_argument("--timeout", type=int, default=120)
    a = p.parse_args()
    if not 1 <= a.seconds <= 300 or a.timeout < 1:
        p.error("expected 1–300 seconds and a positive timeout")
    try:
        import numpy as np
    except ImportError:
        p.error("NumPy unavailable")
    info, code = inspect(a.input, timeout=a.timeout)
    ffmpeg = capabilities()["ffmpeg"]
    if code or not ffmpeg:
        p.error(info.get("error") or "Check FFmpeg, FFprobe and file metadata")
    valid = info["stream_indices"]["audio"]
    if not valid or (a.stream is not None and a.stream not in valid):
        p.error("No matching audio stream")
    index = valid[0] if a.stream is None else a.stream
    command = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-copyts", "-start_at_zero",
               *INPUT_OPTIONS, "-i", info["file"], "-map", f"0:{index}", "-vn",
               "-af", "aresample=24000:first_pts=0", "-ac", "2", "-t", str(a.seconds),
               "-f", "f32le", "pipe:1"]
    try:
        run = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=a.timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        p.error(str(exc))
    if run.returncode or not run.stdout:
        p.error(run.stderr[-800:].decode("utf-8", "replace") or "No decoded audio samples")
    audio = np.frombuffer(run.stdout, "<f4").reshape(-1, 2)
    if not np.isfinite(audio).all():
        p.error("Invalid decoded samples")
    # Left/right energy is averaged after the transform so opposite phases do not cancel.
    width = 24*a.window_ms
    freq = np.fft.rfftfreq(width, 1/24000)
    taper = np.hanning(width)[:, None]
    bands = [(0, 250), (250, 2500), (2500, 12001)]
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["start_ms", "samples_per_channel", "rms_linear", "low_power", "mid_power", "high_power"])
    for start in range(0, len(audio), width):
        chunk = audio[start:start+width]
        rms = float(np.sqrt(np.mean(chunk.astype(float)**2)))
        pad = np.pad(chunk, ((0, width-len(chunk)), (0, 0))) if len(chunk)<width else chunk
        spectrum = np.abs(np.fft.rfft(pad*taper, axis=0)/width)**2
        energy = spectrum.mean(axis=1)
        w.writerow([start//24, len(chunk), f"{rms:.8g}"] + [
            f"{energy[(freq>=lo)&(freq<hi)].sum():.8g}" for lo, hi in bands])
    print(f"Audio stream {index}, analyzed {len(audio)/24000:.4f}s, requested cap {a.seconds}s", file=sys.stderr)


if __name__ == "__main__":
    main()
