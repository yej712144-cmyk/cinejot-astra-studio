#!/usr/bin/env python3
"""Check tracked boxes or paired audio and visual timestamps. No media decoding."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys

from check_timeline import milliseconds


def num(value):
    try:
        v = Decimal(value)
    except InvalidOperation:
        raise ValueError("数值缺失或无效")
    if not v.is_finite() or abs(v) > 10**14:
        raise ValueError("数值非有限或超出范围")
    return v


def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        names = reader.fieldnames or []
        missing = set(fields.split()) - set(names)
        if missing or len(set(names)) != len(names) or "" in names:
            raise ValueError("表头缺失或重复 " + " ".join(sorted(missing)))
        for r in reader:
            if None in r or None in r.values():
                raise ValueError(f"第 {reader.line_num} 行列数不匹配")
            yield reader.line_num, {k: v.strip() for k, v in r.items()}


def sync(a):
    events, seen = [], set()
    for line, r in rows(a.sync, "cue_id start_time visual_time sync_tolerance_ms"):
        try:
            if not r["cue_id"] or r["cue_id"] in seen:
                raise ValueError("cue_id 缺失或重复")
            seen.add(r["cue_id"])
            sound = milliseconds(r["start_time"], timecode=True)
            image = milliseconds(r["visual_time"], timecode=True)
            tol = num(r["sync_tolerance_ms"])
            expected = num(r.get("expected_offset_ms") or "0")
            uncertainty = num(r.get("uncertainty_ms") or "0")
            if min(tol, uncertainty) < 0:
                raise ValueError("容差和测量不确定度不得为负")
            error = sound - image - expected
            status = ("outside" if abs(error) - uncertainty > tol else
                      "within" if abs(error) + uncertainty <= tol else "uncertain")
            events.append(dict(cue_id=r["cue_id"], visual_ms=image, audio_ms=sound,
                               audio_minus_visual_ms=sound-image, expected_offset_ms=float(expected),
                               residual_ms=float(error), tolerance_ms=float(tol),
                               uncertainty_ms=float(uncertainty), result=status))
        except ValueError as e:
            raise ValueError(f"第 {line} 行 {e}") from e
    if not events:
        raise ValueError("没有配对事件")
    events.sort(key=lambda e: e["visual_ms"])
    status = "outside" if any(e["result"] == "outside" for e in events) else (
             "uncertain" if any(e["result"] == "uncertain" for e in events) else "within")
    delta = None
    if events[-1]["visual_ms"] != events[0]["visual_ms"]:
        delta = events[-1]["residual_ms"] - events[0]["residual_ms"]
    return dict(status=status, pairs=events, last_minus_first_residual_ms=delta,
                note="Positive means sound is late. Zero uncertainty assumes timestamps as entered. Check pairing and measurement limits separately."), int(status != "within")


def tracks(a):
    previous, issues, summary = {}, [], {}
    fields = "object_id frame_index pts_seconds x y width height coordinate_space status"
    for line, r in rows(a.tracks, fields):
        try:
            oid, state = r["object_id"], r["status"]
            if not oid or state not in ("tracked", "occluded", "lost", "interpolated", "manual"):
                raise ValueError("检查 object_id 和 status")
            i, t = int(r["frame_index"]), num(r["pts_seconds"])
            if i < 0:
                raise ValueError("负帧号")
            if oid in previous:
                j, u = previous[oid]
                if i <= j or t <= u:
                    raise ValueError("同一 ID 的帧号和时间需严格递增")
                if a.dense and i != j+1:
                    issues.append(dict(line=line, issue=f"{oid} 缺失帧 {j+1}–{i-1}"))
            previous[oid] = (i, t)
            box = [r[k] for k in ("x", "y", "width", "height")]
            if state == "lost" and any(box):
                raise ValueError("lost 行不应填写坐标")
            if not any(box):
                if state not in ("lost", "occluded"):
                    raise ValueError("缺少框")
            else:
                x, y, w, h = map(num, box)
                space = r["coordinate_space"]
                if space not in ("normalized", "pixel"):
                    raise ValueError("只校验 pixel 和 normalized 框")
                if min(w, h) <= 0:
                    raise ValueError("框尺寸应为正")
                bounds = (1, 1) if space == "normalized" else a.size
                if min(x, y) < 0 or (bounds and (x+w > bounds[0] or y+h > bounds[1])):
                    raise ValueError("框超出画面，核对裁切与坐标系")
            counts = summary.setdefault(oid, {})
            label = state if any(box) else state + "_no_box"
            counts[label] = counts.get(label, 0) + 1
        except ValueError as e:
            issues.append(dict(line=line, issue=str(e)))
    if not previous and not issues:
        raise ValueError("没有轨迹记录")
    return dict(status="failed" if issues else "ok", by_id=summary, issues=issues,
                note="Structural check only. Identity, drift and cut resets require image evidence."), int(bool(issues))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--tracks", type=Path)
    group.add_argument("--sync", type=Path)
    p.add_argument("--size", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"))
    p.add_argument("--dense", action="store_true", help="Require consecutive frames per ID")
    a = p.parse_args()
    if (a.sync and (a.size or a.dense)) or (a.size and min(a.size) < 1):
        p.error("--dense and positive --size only apply to tracks")
    try:
        data, status = sync(a) if a.sync else tracks(a)
    except (OSError, ValueError, csv.Error, ArithmeticError) as exc:
        data, status = {"status": "error", "error": str(exc)}, 2
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return status


if __name__ == "__main__":
    sys.exit(main())
