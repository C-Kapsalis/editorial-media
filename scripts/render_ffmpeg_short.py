#!/usr/bin/env python3
"""Render a simple 15s vertical kinetic-text Short with ffmpeg.

Input: path to queue JSON
Output: short.mp4 in cwd
"""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path


def escape_drawtext(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: render_ffmpeg_short.py <queue.json>", file=sys.stderr)
        return 2

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    lines = [str(x).strip() for x in data.get("lines") or [] if str(x).strip()]
    if not lines:
        lines = [str(data.get("title") or "Positioning note")]

    # Up to 3 beats, ~5s each
    beats = lines[:3]
    while len(beats) < 3:
        beats.append(beats[-1])

    wrapped = []
    for b in beats:
        wrapped.append("\n".join(textwrap.wrap(b, width=28)[:4]) or b)

    # Background + three timed text overlays
    # 0-5s, 5-10s, 10-15s
    filters = []
    for i, text in enumerate(wrapped):
        start = i * 5
        end = start + 5
        t = escape_drawtext(text)
        filters.append(
            f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            f"text='{t}':fontcolor=white:fontsize=54:line_spacing=12:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:"
            f"enable='between(t,{start},{end})':"
            f"box=1:boxcolor=black@0.45:boxborderw=24"
        )

    # subtle footer
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        "text='c_kapsalis_tech':fontcolor=white@0.7:fontsize=28:"
        "x=(w-text_w)/2:y=h-120"
    )

    vf = ",".join(filters)
    out = Path("short.mp4")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "color=c=0x0B1220:s=1080x1920:d=15:r=30",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-t",
        "15",
        str(out),
    ]
    print("Running:", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)
    print(f"Wrote {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
