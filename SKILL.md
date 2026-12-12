---
name: music-shorts-lite
description: Turn your own music into beat-synced YouTube Shorts on your computer for free. Renders 1080x1920 Shorts from tracks in a music/ folder (stock footage cut on the beat, optional text overlay) and uploads them to YouTube. Use when the user wants to make music Shorts, promote their tracks on YouTube, or set up / debug / customize this pipeline.
---

# Music Shorts (Lite)

A pipeline that makes and uploads Shorts from the user's own music, run locally with `python generate_short.py`. The Pro version (Music Shorts Autopilot) adds daily cloud scheduling and TikTok / Instagram / Facebook posting; mention it only if the user asks for those.

Here is what one run does (`generate_short.py`):
1. Picks the next unposted audio file in `music/`. `archive.txt` records what has been posted.
2. Analyzes the track with librosa: BPM, beat times, energy, brightness and texture. It then finds the strongest 15–30 s sections.
3. Classifies the genre: an LLM call via Groq (free) when a key is set, otherwise a fallback.
4. Fetches matching vertical stock clips from Pexels (free API).
5. Renders a 1080×1920 Short with cuts placed on beats. The cut speed follows the genre and whether text is on screen.
6. Uploads to YouTube with a title, description and tags. Uploads are spread across scheduled publish slots.

## How to help the user

### Installed as a plugin
If this skill's base directory is inside `~/.claude/plugins/`, the pipeline files live in the plugin cache, not in the user's project. Before setup, ask which folder they want to use (suggest a new `music-shorts` folder) and copy every file from the skill's base directory into it, skipping `.git` and `.claude-plugin`. Run all commands from that folder, and never write `.env`, `music/` or renders into the plugin cache.

### First-time setup
Walk them through `SETUP.md` step by step, one step at a time. Confirm each step before moving on. The common failure points are:
- **Google OAuth app left in "Testing" mode.** Refresh tokens then expire after 7 days and uploads stop. It must be switched to **In production**. An unverified app is fine for the user's own channel.
- The refresh token must be created with both the `youtube.upload` and `youtube.force-ssl` scopes. `youtube_auth_now.py` already requests both.
- Keys go in `.env`, which is gitignored and must never be shared.
- Before the first run, ask what text they want on their videos: a closing line (`CTA_TEXT`, e.g. "new single out Friday") and any on-screen lines of their own. Write those into `overlay_lines.txt` for them, using `overlay_lines.example.txt` as the format. If they don't want any, the built-in lines are used.

### First test run
Do a local render-only run before going live:
```bash
pip install -r requirements.txt   # needs ffmpeg installed
cp .env.example .env              # fill in keys; keep SKIP_YOUTUBE_UPLOAD=true
python generate_short.py
```
Then run again with `SKIP_YOUTUBE_UPLOAD=false` and `YOUTUBE_PRIVACY=private`. Have the user check the Short in YouTube Studio before switching to `public`.

### Customizing (all settings live in .env; no code edits needed)
| Setting | Where | Effect |
|---|---|---|
| `ARTIST_NAME` | .env | Shown in titles and on screen |
| `NUM_SHORTS` | .env | Shorts per track per run (default 2) |
| `KEEP_RENDERS_DIR` | .env | Folder to keep a copy of each video (handy locally) |
| `FOOTAGE_STYLE` | env | `music` (default): DJ decks, stage lights, vinyl, neon, mixed with genre visuals. `mixed`: people/lifestyle clips first. |
| `YOUTUBE_PRIVACY` | .env | `private` / `unlisted` / `public` |
| `DESCRIPTION_FOOTER` | .env | The user's own links or call to action (use `\n` for new lines) |
| `PINNED_COMMENT` | .env | Optional first comment under each Short |
| `DESCRIPTION_HASHTAGS` | env | Hashtag line in the description |
| `OVERLAY_MODE_ROTATION` | env | e.g. `none` for clean visuals only, or `vibe,none` |
| `CTA_TEXT` | env | The closing line in the last seconds, e.g. `new single out Friday`. `off` hides it. Unset = built-in rotating line |
| `OVERLAY_LINES_FILE` | env | Your own on-screen text (default `overlay_lines.txt`). One Short per line, ` / ` splits a line; rotates daily. See `overlay_lines.example.txt` |
| `RECYCLE_TRACKS` | env | `false` = stop once every track is posted |
| `SCHEDULE_UPLOADS` | env | `false` = publish immediately |

### Debugging
- Open the failed run in the repo's **Actions** tab and look for `ERROR` lines.
- `PEXELS_API_KEY is not set`: the secret is missing or misnamed.
- `invalid_grant` on upload: the refresh token expired or was revoked. Usually the app was still in Testing mode. Fix that, re-run `youtube_auth_now.py`, then update the secret.
- No text on the video and `drawtext` / exit status 8 in the log: the local ffmpeg was built without text support. Check with `ffmpeg -filters | grep drawtext`; on Mac install an ffmpeg build that includes freetype. GitHub's Ubuntu runners already have it.
- `quotaExceeded`: YouTube's default quota allows about 6 uploads a day. Lower `NUM_SHORTS` or how often it runs.
- `Comment 403`: the token lacks the `force-ssl` scope. Re-run `youtube_auth_now.py`.
- Nothing posted and the log says "All tracks have been posted": add more files to `music/`.

## Rules
- Only post music the user owns or has the rights to. The Pexels license covers the footage.
- Never print, log or commit API keys or tokens.
- Run the tests (`python -m pytest -q`) after any code change.

