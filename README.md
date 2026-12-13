# editorial-media

Public media assets for @c_kapsalis_tech editorial posts (diagrams, short videos).

## YouTube Shorts pipeline

1. A script JSON lands in `queue/` (written by the daily editorial automation).
2. GitHub Action renders a **15s vertical (1080x1920)** video.
3. Output is published as a **GitHub Release asset** (stable public URL).
4. Buffer can ingest that URL and schedule a YouTube Short.

### Modes

| Mode | Cost | Quality | How |
|------|------|---------|-----|
| `ffmpeg` (**default**) | Free | Branded ASS kinetic text | No secrets; libass + drawbox chrome |
| `remotion` | Free | Spring motion UI | npm + Chrome in CI |
| `openrouter` | Paid (~$0.02–0.10+/s) | AI B-roll | Requires `OPENROUTER_API_KEY` secret |

**API keys are never committed.** They live only in GitHub Actions secrets.

### Brand (ffmpeg ASS)
- Navy plate `#0B1220`, teal accent `#3ECFCF`
- Layer tag, 3 judgment beats, handle, end card with `github.com/C-Kapsalis`
- Word-safe wrap via Python → ASS (no mid-word □)

### Queue format (`queue/*.json`)

```json
{
  "id": "2026-12-13-model-registry",
  "title": "Model registry still means three things",
  "layer": "Registry",
  "lines": [
    "Model registry still means three different things.",
    "Artifact store. Promotion gate. Full lineage workflow.",
    "Loose category names stop helping the buyer choose."
  ],
  "description": "Positioning note. More: https://github.com/C-Kapsalis",
  "mode": "ffmpeg"
}
```

### Trigger

- Automatic: push to `queue/**.json` on `main`
- Manual: Actions → Render Short → Run workflow

### Output

Release tag `short-<id>` with `short.mp4`.  
Example: `https://github.com/C-Kapsalis/editorial-media/releases/download/short-<id>/short.mp4`
