# Setup (about 20 minutes, all free)

You need: Python 3.10+, ffmpeg, a YouTube channel, and some music you own.

## 1. Install
```bash
pip install -r requirements.txt     # plus ffmpeg: brew install ffmpeg / apt install ffmpeg
cp .env.example .env
```

## 2. Add your music
Put your `.mp3` / `.wav` / `.m4a` files in the `music/` folder. The file name becomes the song title (`Late_Night_Drive.mp3` → "Late Night Drive").

## 3. Free Pexels key (stock footage)
1. Sign up at https://www.pexels.com/api/ and copy your API key.

## 4. Free Groq key (writes descriptions and picks the genre). Optional but recommended.
1. Sign up at https://console.groq.com, go to **API Keys**, and create a key.

## 5. YouTube upload access (the only fiddly part)
1. Go to https://console.cloud.google.com and create a project.
2. Open **APIs & Services → Library**, search for **YouTube Data API v3**, and click **Enable**.
3. Open **APIs & Services → OAuth consent screen**:
   - User type: **External**. Fill in the app name and your email.
   - Add yourself as a test user.
   - **Important:** after saving, click **Publish app** so the status reads **In production**.
     If you skip this, Google expires your login after 7 days and uploads silently stop.
     You do not need Google verification to use the app on your own channel. Click through the "unverified app" warning when you log in.
4. Open **APIs & Services → Credentials → Create credentials → OAuth client ID**:
   - Application type: **Web application**.
   - Authorized redirect URI: `http://localhost:8080/callback`
   - Copy the **Client ID** and **Client secret**.
5. On your computer, in this folder:
   ```bash
   pip install python-dotenv requests
   cp .env.example .env    # put your client ID and secret in .env
   python youtube_auth_now.py
   ```
   A browser window opens. Log in with the Google account that owns your channel and allow access. The script prints a **refresh token**, so treat it like a password.

## 6. Put the keys in `.env`
Fill in `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`, `PEXELS_API_KEY`, `GROQ_API_KEY` and `ARTIST_NAME`.
Never share or commit `.env`.

## 7. Test, then post
1. Keep `SKIP_YOUTUBE_UPLOAD=true` and set `KEEP_RENDERS_DIR=renders`, then run `python generate_short.py`. Watch the video in `renders/`.
2. Set `SKIP_YOUTUBE_UPLOAD=false` and `YOUTUBE_PRIVACY=private`, run again, and check YouTube Studio.
3. Happy? Set `YOUTUBE_PRIVACY=public`. Run it whenever you want new Shorts.

Stuck? Open this folder in Claude Code and ask it. The included `SKILL.md` teaches it how this pipeline works.

## Want it fully hands-off?
**Music Shorts Autopilot (Pro)** runs every day by itself in free GitHub cloud runners, and also posts to
TikTok, Instagram Reels and Facebook Reels. Get it here: https://www.agensi.io/skills/music-shorts-autopilot
