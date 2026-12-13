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
| `ffmpeg` (default) | Free | Clean kinetic text | No secrets needed |
| `openrouter` | Paid (~$0.02–0.10+/s) | AI video | Requires `OPENROUTER_API_KEY` secret |

**API keys are never committed.** They live only in GitHub Actions secrets. The public workflow file only references `${{ secrets.OPENROUTER_API_KEY }}` — outsiders cannot read the value.

### One-time setup (you)

1. Repo already exists (this one).
2. Optional: GitHub → Settings → Secrets and variables → Actions → New repository secret:
   - Name: `OPENROUTER_API_KEY`
   - Value: your OpenRouter key
3. Optional: set default mode via repo variable `SHORTS_MODE` = `ffmpeg` or `openrouter`.

### Queue format (`queue/*.json`)

```json
{
  "id": "2026-12-13-model-registry",
  "title": "Model registry still means three things",
  "lines": [
    "Model registry still means three different things.",
    "Artifact store. Promotion gate. Full lineage workflow.",
    "Loose category names stop helping the buyer choose."
  ],
  "description": "Positioning note on overloaded MLOps category terms.",
  "mode": "ffmpeg"
}
```

- `lines`: 2–4 short beats for on-screen text (ffmpeg mode).
- `mode`: `ffmpeg` | `openrouter` (optional; falls back to repo default).
- For OpenRouter, `lines` are joined into the video prompt; keep them visual and concrete.

### Trigger

- Automatic: push to `queue/**.json` on `main`
- Manual: Actions → Render Short → Run workflow

### Output

Release tag `short-<id>` with `short.mp4`.  
Example URL pattern:
`https://github.com/C-Kapsalis/editorial-media/releases/download/short-<id>/short.mp4`
