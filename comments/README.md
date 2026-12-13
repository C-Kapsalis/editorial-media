# Auto first comment on YouTube Shorts

Each `queue/*.json` can include a Grok-written **`pinComment`** (judgment question).
After Buffer publishes the Short, this workflow matches the video by **exact title** and posts that comment via the YouTube Data API.

Pinning still requires one tap in YouTube Studio (API cannot pin).

## One-time OAuth setup (you)

1. Google Cloud Console → create (or reuse) a project → enable **YouTube Data API v3**.
2. Credentials → **OAuth client ID** → type **Desktop app**. Copy Client ID + Client Secret.
3. Get a **refresh token** with scope `https://www.googleapis.com/auth/youtube.force-ssl`:

```bash
# Option A: OAuth 2.0 Playground (developers.google.com/oauthplayground)
# - Gear → Use your own OAuth credentials
# - Scope: https://www.googleapis.com/auth/youtube.force-ssl
# - Authorize → Exchange code → copy refresh_token
```

4. GitHub → `C-Kapsalis/editorial-media` → Settings → Secrets and variables → Actions:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`

5. Actions → **Post first comment** → Run workflow (test).

## Queue field

```json
{
  "title": "Inference is not the control plane",
  "pinComment": "Do you buy the engine or the control plane first when you map serving?"
}
```

Titles in Buffer/YouTube **must match** `queue.title` exactly (they already do from our scheduler).

## State

`comments/posted.json` tracks video IDs already commented so we never double-post.
