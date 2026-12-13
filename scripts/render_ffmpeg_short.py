#!/usr/bin/env python3
"""Render a branded 15s vertical kinetic-text Short with ffmpeg.

Brand (v2):
  bg #0B1220, accent #3ECFCF, white type
  left accent bar, layer tag, progress dots, 1s end card

Input: path to queue JSON
Output: short.mp4 in cwd
"""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

BG = "0x0B1220"
ACCENT = "0x3ECFCF"
WHITE = "white"


def escape_drawtext(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace("\n", "\\n")
    )


def wrap_beat(text: str, width: int = 24, max_lines: int = 4) -> str:
    text = " ".join(str(text).split())
    lines = textwrap.wrap(
        text,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
    )[:max_lines]
    return "\n".join(lines) if lines else text


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: render_ffmpeg_short.py <queue.json>", file=sys.stderr)
        return 2

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    title = str(data.get("title") or "Positioning note").strip()
    layer = str(data.get("layer") or "MLOps stack").strip().upper()
    lines = [str(x).strip() for x in data.get("lines") or [] if str(x).strip()]
    if not lines:
        lines = [title]

    beats = lines[:3]
    while len(beats) < 3:
        beats.append(beats[-1])
    wrapped = [wrap_beat(b) for b in beats]

    filters: list[str] = []

    # Left accent bar (full duration)
    filters.append(
        f"drawbox=x=0:y=0:w=12:h=1920:color={ACCENT}:t=fill"
    )

    # Thin top accent line under safe zone
    filters.append(
        f"drawbox=x=48:y=160:w=984:h=3:color={ACCENT}@0.85:t=fill"
    )

    # Layer tag (persistent)
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"text='{escape_drawtext(layer)}':fontcolor={ACCENT}:fontsize=28:"
        "x=56:y=100"
    )

    # Three judgment beats (0-5, 5-10, 10-14) — leave last 1s for end card
    for i, text in enumerate(wrapped):
        start = i * 5
        end = 14 if i == 2 else start + 5
        t = escape_drawtext(text)
        filters.append(
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            f"text='{t}':fontcolor={WHITE}:fontsize=50:line_spacing=18:"
            f"x=(w-text_w)/2:y=(h-text_h)/2-40:"
            f"enable='between(t,{start},{end})':"
            f"box=1:boxcolor=black@0.50:boxborderw=32"
        )

    # Progress dots under center (active = accent)
    # Positions centered around mid
    dot_ys = 1520
    for i, x in enumerate([490, 540, 590]):
        # inactive ring-ish dots full time, active filled during beat
        filters.append(
            f"drawbox=x={x}:y={dot_ys}:w=14:h=14:color=white@0.25:t=fill"
        )
        start = i * 5
        end = 14 if i == 2 else start + 5
        filters.append(
            f"drawbox=x={x}:y={dot_ys}:w=14:h=14:color={ACCENT}:t=fill:"
            f"enable='between(t,{start},{end})'"
        )

    # Handle footer (0-14s)
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        "text='c_kapsalis_tech':fontcolor=white@0.65:fontsize=26:"
        "x=(w-text_w)/2:y=h-120:"
        "enable='lt(t,14)'"
    )

    # End card (14-15s): title + handle + accent
    end_title = escape_drawtext(wrap_beat(title, width=28, max_lines=3))
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"text='{end_title}':fontcolor={WHITE}:fontsize=44:line_spacing=14:"
        "x=(w-text_w)/2:y=(h-text_h)/2-60:"
        "enable='gte(t,14)'"
    )
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        f"text='Where it sits in the stack':fontcolor={ACCENT}:fontsize=28:"
        "x=(w-text_w)/2:y=(h/2)+80:"
        "enable='gte(t,14)'"
    )
    filters.append(
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        "text='c_kapsalis_tech':fontcolor=white@0.8:fontsize=28:"
        "x=(w-text_w)/2:y=h-120:"
        "enable='gte(t,14)'"
    )

    vf = ",".join(filters)
    out = Path("short.mp4")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c={BG}:s=1080x1920:d=15:r=30",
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
