# Short brand template (v2)

Positioning kinetic-text Shorts for @c_kapsalis_tech.

## Visual system
- Canvas: 1080×1920, 15s, 30fps
- Background: `#0B1220` (deep navy)
- Accent: `#3ECFCF` (teal — stack / boundary clarity)
- Text: white
- Secondary text: white @ 70%

## Layout (safe zones)
- Top 180px: layer tag + accent bar (keep clear of YouTube UI)
- Center: judgment text, max ~4 lines, word-safe wrap
- Bottom 160px: handle + progress dots

## Motion structure
| Time | Content |
|------|---------|
| 0–5s | Beat 1 — setup / category tension |
| 5–10s | Beat 2 — the distinction |
| 10–14s | Beat 3 — judgment |
| 14–15s | End card — title + handle |

## Voice on screen
- One judgment per Short
- No hype, no employer product pitch
- Layer tag is a stack placement (Catalog, Serving, Processing, Platform, Features)

## Queue JSON fields
```json
{
  "id": "...",
  "title": "...",
  "layer": "Serving",
  "lines": ["beat1", "beat2", "beat3"],
  "description": "caption for YouTube",
  "mode": "ffmpeg"
}
```
