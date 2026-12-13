# Short brand template (v3 — Remotion)

Positioning kinetic-text Shorts for @c_kapsalis_tech.

## Stack
- **Default renderer:** Remotion (React motion) via GitHub Actions
- **Fallback:** ffmpeg (`mode: ffmpeg` in queue JSON)
- **Paid option:** OpenRouter (`mode: openrouter`)

## Visual system
- Canvas: 1080×1920, 15s, 30fps
- Background: `#0B1220`
- Accent: `#3ECFCF`
- Text: white, system UI / Inter stack
- Motion: spring-in per beat, progress dots, 1s end card

## Layout
- Left teal accent bar
- Layer tag (uppercase) top-left
- Center judgment card with left accent edge
- Progress dots + handle in lower safe zone
- End card: title + tagline + handle

## Queue JSON
```json
{
  "id": "...",
  "title": "...",
  "layer": "Serving",
  "lines": ["beat1", "beat2", "beat3"],
  "description": "YouTube caption",
  "mode": "remotion"
}
```

## Local preview
```bash
npm install
npm run studio
```
