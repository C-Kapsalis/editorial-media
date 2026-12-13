#!/usr/bin/env python3
"""Render a branded 15s vertical Short with ASS (libass) + ffmpeg.

Brand system:
  bg #0B1220, accent #3ECFCF, white type
  left accent bar, layer tag, 3 timed judgment beats, handle, 1s end card

ASS handles word-safe wrapping and outlines. drawbox only for chrome bars.

Input: path to queue JSON
Output: short.mp4 in cwd
"""
from __future__ import annotations

import json
import subprocess
import sys
import textwrap
import tempfile
from pathlib import Path

W, H = 1080, 1920
DURATION = 15.0
FPS = 30
BG = "0x0B1220"
ACCENT_BOX = "0x3ECFCF"

# ASS colours: &HAABBGGRR
ASS_WHITE = "&H00FFFFFF"
ASS_ACCENT = "&H00CFCF3E"  # #3ECFCF
ASS_MUTED = "&H00A0A8B8"
ASS_BLACK = "&H00000000"
ASS_SHADOW = "&H80000000"


def ass_escape(s: str) -> str:
    """Escape ASS special characters in dialogue text."""
    return (
        s.replace("\\", "\\\\")
        .replace("{", "\\{")
        .replace("}", "\\}")
        .replace("\n", r"\N")
    )


def wrap_beat(text: str, width: int = 22, max_lines: int = 4) -> str:
    text = " ".join(str(text).split())
    lines = textwrap.wrap(
        text,
        width=width,
        break_long_words=False,
        break_on_hyphens=False,
    )[:max_lines]
    return "\n".join(lines) if lines else text


def ts(seconds: float) -> str:
    """ASS timestamp H:MM:SS.cc"""
    if seconds < 0:
        seconds = 0.0
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass(
    layer: str,
    beats: list[str],
    title: str,
    handle: str = "@c_kapsalis_tech",
    tagline: str = "Where it sits in the stack",
    github: str = "github.com/C-Kapsalis",
) -> str:
    layer_u = layer.upper()
    wrapped = [wrap_beat(b) for b in beats]
    end_title = wrap_beat(title, width=26, max_lines=3)

    # Beat windows: 0-4.6, 4.6-9.2, 9.2-13.8; end card 13.8-15
    windows = [(0.0, 4.6), (4.6, 9.2), (9.2, 13.8)]

    lines: list[str] = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {W}",
        f"PlayResY: {H}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: None",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        # Layer tag — top-left, teal, no outline box
        f"Style: Layer,DejaVu Sans,{28},{ASS_ACCENT},{ASS_ACCENT},{ASS_BLACK},{ASS_SHADOW},"
        "1,0,0,0,100,100,0,0,1,0,0,7,56,56,100,1",
        # Main judgment beat — center, white, thick outline
        f"Style: Beat,DejaVu Sans,{52},{ASS_WHITE},{ASS_WHITE},{ASS_BLACK},{ASS_SHADOW},"
        "1,0,0,0,100,100,0,0,1,4,0,5,72,72,0,1",
        # Handle footer
        f"Style: Handle,DejaVu Sans,{26},{ASS_MUTED},{ASS_MUTED},{ASS_BLACK},{ASS_SHADOW},"
        "0,0,0,0,100,100,0,0,1,0,0,2,40,40,100,1",
        # End card title
        f"Style: EndTitle,DejaVu Sans,{46},{ASS_WHITE},{ASS_WHITE},{ASS_BLACK},{ASS_SHADOW},"
        "1,0,0,0,100,100,0,0,1,3,0,5,72,72,0,1",
        # End card tagline
        f"Style: Tagline,DejaVu Sans,{28},{ASS_ACCENT},{ASS_ACCENT},{ASS_BLACK},{ASS_SHADOW},"
        "0,0,0,0,100,100,0,0,1,0,0,2,40,40,520,1",
        # GitHub line on end card
        f"Style: GitHub,DejaVu Sans,{24},{ASS_MUTED},{ASS_MUTED},{ASS_BLACK},{ASS_SHADOW},"
        "0,0,0,0,100,100,0,0,1,0,0,2,40,40,80,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    # Layer tag full duration
    lines.append(
        f"Dialogue: 0,{ts(0)},{ts(DURATION)},Layer,,0,0,0,,{ass_escape(layer_u)}"
    )

    # Handle during beats
    lines.append(
        f"Dialogue: 0,{ts(0)},{ts(13.8)},Handle,,0,0,0,,{ass_escape(handle)}"
    )

    # Three judgment beats with short fade
    for i, text in enumerate(wrapped):
        start, end = windows[i]
        body = ass_escape(text)
        # \fad(200,150) fade in/out
        lines.append(
            f"Dialogue: 0,{ts(start)},{ts(end)},Beat,,0,0,0,,"
            f"{{\\fad(200,150)}}{body}"
        )

    # End card
    lines.append(
        f"Dialogue: 0,{ts(13.8)},{ts(DURATION)},EndTitle,,0,0,0,,"
        f"{{\\fad(180,0)}}{ass_escape(end_title)}"
    )
    lines.append(
        f"Dialogue: 0,{ts(13.8)},{ts(DURATION)},Tagline,,0,0,0,,"
        f"{{\\fad(180,0)}}{ass_escape(tagline)}"
    )
    lines.append(
        f"Dialogue: 0,{ts(13.8)},{ts(DURATION)},GitHub,,0,0,0,,"
        f"{{\\fad(180,0)}}{ass_escape(github)}"
    )
    # Handle on end card too
    lines.append(
        f"Dialogue: 0,{ts(13.8)},{ts(DURATION)},Handle,,0,0,0,,"
        f"{{\\fad(180,0)}}{ass_escape(handle)}"
    )

    return "\n".join(lines) + "\n"


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: render_ffmpeg_short.py <queue.json>", file=sys.stderr)
        return 2

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    title = str(data.get("title") or "Positioning note").strip()
    layer = str(data.get("layer") or "MLOps stack").strip()
    lines_in = [str(x).strip() for x in data.get("lines") or [] if str(x).strip()]
    if not lines_in:
        lines_in = [title]

    beats = lines_in[:3]
    while len(beats) < 3:
        beats.append(beats[-1])

    ass_text = build_ass(layer=layer, beats=beats, title=title)

    with tempfile.TemporaryDirectory() as tmp:
        ass_path = Path(tmp) / "short.ass"
        ass_path.write_text(ass_text, encoding="utf-8")

        # Chrome bars (ASS is weak at full-height thin geometry)
        # Left accent bar + thin top rule under safe zone
        vf = (
            f"drawbox=x=0:y=0:w=12:h={H}:color={ACCENT_BOX}:t=fill,"
            f"drawbox=x=48:y=160:w=984:h=3:color={ACCENT_BOX}@0.85:t=fill,"
            f"ass={ass_path}"
        )

        out = Path("short.mp4")
        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c={BG}:s={W}x{H}:d={DURATION}:r={FPS}",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-t",
            str(DURATION),
            str(out),
        ]
        print("Running:", " ".join(cmd), flush=True)
        subprocess.check_call(cmd)
        print(f"Wrote {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
