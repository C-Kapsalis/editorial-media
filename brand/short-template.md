# Short brand template (v4 — branded ASS default)

Positioning kinetic-text Shorts for @c_kapsalis_tech.

## Stack
- **Default renderer:** branded ASS + ffmpeg (libass) via GitHub Actions — free, word-safe wrap
- **Optional motion:** Remotion (`mode: remotion`)
- **Paid option:** OpenRouter (`mode: openrouter`)

## Visual system
- Canvas: 1080×1920, 15s, 30fps
- Background: `#0B1220`
- Accent: `#3ECFCF` (left bar + top rule + layer + tagline)
- Text: white DejaVu Sans Bold, thick black outline
- Motion: fade in/out per beat; 1.2s end card

## Layout
- Left teal accent bar (12px)
- Thin top accent rule under safe zone
- Layer tag (uppercase) top-left
- Center judgment beats (3× ~4.6s)
- Handle `@c_kapsalis_tech` lower safe zone
- End card: title + tagline + github.com/C-Kapsalis + handle

## Queue JSON
```json
{
  "id": "...",
  "title": "...",
  "layer": "Serving",
  "lines": ["beat1", "beat2", "beat3"],
  "description": "YouTube caption — ends with More: https://github.com/C-Kapsalis",
  "mode": "ffmpeg"
}
```

## Local render
```bash
# needs ffmpeg + fonts-dejavu
python3 scripts/render_ffmpeg_short.py queue/your-item.json
```
