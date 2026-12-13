#!/usr/bin/env python3
"""Optional: generate a 9:16 Short via OpenRouter Video API.

Requires env OPENROUTER_API_KEY. This is PAID — not free.
Docs: https://openrouter.ai/docs (video generation)
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://openrouter.ai/api/v1"
# Cheap-ish vertical-capable default; override with OPENROUTER_VIDEO_MODEL
DEFAULT_MODEL = os.environ.get(
    "OPENROUTER_VIDEO_MODEL", "x-ai/grok-imagine-video-1.5-lite"
)


def http_json(method: str, url: str, body: dict | None, key: str) -> dict:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/C-Kapsalis/editorial-media",
            "X-Title": "editorial-media-shorts",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"OpenRouter HTTP {e.code}: {err}") from e


def main() -> int:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set (use GitHub Actions secret)")

    if len(sys.argv) < 2:
        print("usage: render_openrouter_short.py <queue.json>", file=sys.stderr)
        return 2

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    lines = [str(x).strip() for x in data.get("lines") or [] if str(x).strip()]
    title = str(data.get("title") or "MLOps positioning note")
    prompt = (
        "Vertical 9:16 tech editorial short, clean modern dark UI aesthetic, "
        "no logos of commercial vendors, no readable tiny text clutter. "
        f"Theme: {title}. Visual beats: " + " | ".join(lines[:4])
    )

    # Request shape can vary by model; this follows OpenRouter video generate pattern.
    gen = http_json(
        "POST",
        f"{API}/videos",
        {
            "model": DEFAULT_MODEL,
            "prompt": prompt,
            "aspect_ratio": "9:16",
            "duration": 15,
            "resolution": "720p",
        },
        key,
    )

    # Poll if async
    video_url = None
    if isinstance(gen, dict):
        video_url = gen.get("url") or (gen.get("data") or {}).get("url")
        job_id = gen.get("id") or (gen.get("data") or {}).get("id")
        if not video_url and job_id:
            for _ in range(60):
                time.sleep(5)
                st = http_json("GET", f"{API}/videos/{job_id}", None, key)
                status = (st.get("status") or "").lower()
                video_url = st.get("url") or (st.get("data") or {}).get("url")
                if video_url or status in {"completed", "succeeded", "ready"}:
                    if not video_url:
                        video_url = st.get("output") or st.get("video_url")
                    break
                if status in {"failed", "error"}:
                    raise SystemExit(f"OpenRouter job failed: {st}")

    if not video_url:
        raise SystemExit(f"Could not resolve video URL from response: {gen}")

    out = Path("short.mp4")
    with urllib.request.urlopen(video_url, timeout=180) as resp:
        out.write_bytes(resp.read())
    print(f"Wrote {out.resolve()} from OpenRouter ({DEFAULT_MODEL})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
