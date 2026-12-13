#!/usr/bin/env python3
"""Check storyboard and audio cue CSVs. Times are relative to the same project origin."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
import re
import sys


def milliseconds(value, *, timecode=False):
    match = re.fullmatch(r"([0-9]{2,}):([0-5][0-9]):([0-5][0-9])\.([0-9]{3})", value)
    if match:
        h, m, s, ms = map(int, match.groups())
        return ((h * 60 + m) * 60 + s) * 1000 + ms
    if not timecode and re.fullmatch(r"[0-9]+(?:\.[0-9]{1,3})?", value):
        return int(Decimal(value) * 1000)
    raise ValueError("需填写 HH:MM:SS.mmm" if timecode else "需填写非负秒数（最多三位小数）或时间码")


def validate(path, *, shots, start, end, analysis):
    key = "shot_id" if shots else "cue_id"
    required = {key, "start_time", "end_time", "duration_seconds" if shots else "event_type"}
    if analysis:
        required.update({"confidence", "evidence"})
    issues = []
    count = 0
    seen = set()
    cursor = start
    line = 1

    def issue(message):
        issues.append({"line": line, "message": message})

    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, [])
            if not header or required.difference(header):
                issue("缺列 " + ", ".join(sorted(required.difference(header))))
            if len(header) != len(set(header)) or any(not name.strip() for name in header):
                issue("表头有空列名或重名")
            if issues:
                return {"file": str(path), "rows": 0, "issues": issues}, None
            for values in reader:
                line = reader.line_num
                if not values:
                    continue
                count += 1
                if len(values) != len(header):
                    issue(f"列数 {len(values)} 与表头 {len(header)} 不符，请检查逗号和引号")
                    continue
                row = dict(zip(header, (v.strip() for v in values)))
                if not row[key] or row[key] in seen:
                    issue(f"{key} 为空或重复 ({row[key]})")
                seen.add(row[key])
                if not shots and not row["event_type"]:
                    issue("event_type 为空")
                confidence = row.get("confidence", "")
                if (analysis or confidence) and confidence not in {"high", "medium", "low", "unknown"}:
                    issue("confidence 应为 high / medium / low / unknown")
                if analysis and not row["evidence"]:
                    issue("分析记录缺少 evidence")
                try:
                    a = milliseconds(row["start_time"], timecode=True)
                    b = milliseconds(row["end_time"], timecode=True)
                except ValueError as exc:
                    issue(str(exc))
                    continue
                if b < a or (shots and b == a):
                    issue("结束早于开始，或镜头时长为零")
                if a < start or (end is not None and (a >= end or b > end)):
                    issue("超出指定时间范围")
                if shots:
                    if a != cursor:
                        kind = "空隙" if a > cursor else "重叠或乱序"
                        issue(f"{kind}，起点应为 {cursor} ms，实际为 {a} ms")
                    cursor = b
                    duration = row["duration_seconds"]
                    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", duration):
                        issue("duration_seconds 应为十进制秒数")
                    elif Decimal(duration) != Decimal(b - a) / 1000:
                        issue(f"duration_seconds 与起止时间不符，差值为 {b - a} ms")
                elif row.get("sync_tolerance_ms") and not re.fullmatch(
                        r"[0-9]+(?:\.[0-9]+)?", row["sync_tolerance_ms"]):
                    issue("sync_tolerance_ms 应为非负毫秒数")
            if not count:
                issue("表内没有记录")
            elif shots and end is not None and cursor != end:
                issue(f"末镜终点为 {cursor} ms，应为 {end} ms")
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        issue(str(exc))
    return {"file": str(path), "rows": count, "issues": issues}, cursor if shots and not issues else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--storyboard", type=Path)
    parser.add_argument("--audio-cues", type=Path)
    parser.add_argument("--start", default="0", help="Inclusive start in seconds or HH:MM:SS.mmm")
    parser.add_argument("--end", help="Exclusive absolute end in seconds or HH:MM:SS.mmm")
    parser.add_argument("--analysis", action="store_true", help="Require evidence and confidence for each row")
    args = parser.parse_args()
    if not args.storyboard and not args.audio_cues:
        parser.error("provide --storyboard or --audio-cues")
    try:
        start = milliseconds(args.start)
        end = milliseconds(args.end) if args.end is not None else None
    except ValueError as exc:
        parser.error(str(exc))
    if end is not None and end <= start:
        parser.error("--end must be greater than --start")
    checks = []
    if args.storyboard:
        report, last = validate(args.storyboard, shots=True, start=start, end=end, analysis=args.analysis)
        checks.append(report)
        if end is None:
            end = last
    if args.audio_cues:
        report, _ = validate(args.audio_cues, shots=False, start=start, end=end, analysis=args.analysis)
        checks.append(report)
    errors = sum(len(report["issues"]) for report in checks)
    print(json.dumps({"status": "failed" if errors else "ok", "start_ms": start, "end_ms": end,
                      "target_end_checked": args.end is not None, "errors": errors, "checks": checks},
                     ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
