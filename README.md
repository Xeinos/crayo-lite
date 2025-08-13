# crayo-lite (mobile-friendly)

A free, mobile-ready web app for short-form video creation:
- Fake text chat → MP4 (animated bubbles)
- Offline TTS (espeak-ng)
- Split‑screen composer (FFmpeg)
- Hard‑burn captions from SRT

## Deploy (Mobile phone friendly)

### Step 1 — Get this code onto GitHub
1. Download the ZIP from your chat.
2. Open https://github.com on your phone, log in.
3. Tap **+** → **New repository** → name it `crayo-lite` → **Create**.
4. Tap **Add file** → **Upload files** → choose the ZIP → **Commit**.

### Step 2 — Deploy the Backend on Railway
1. Open https://railway.app on your phone, sign in (GitHub).
2. **New Project** → **Deploy from GitHub repo** → pick your `crayo-lite` repo.
3. It will try to deploy the repo root. We want separate services:
   - After project is created, tap **+ New Service** → **Deploy from GitHub** → choose `crayo-lite` again.
   - In **Service Settings → Build**, set **Root Directory** to `backend` and **Build** uses the `Dockerfile` there.
   - Deploy. When it finishes, copy the **Public URL** (e.g. `https://crayo-api.up.railway.app`).
   - Rename this service to `api` for clarity.

### Step 3 — Deploy the Frontend on Railway
1. In the same project: **+ New Service** → **Deploy from GitHub** → choose `crayo-lite`.
2. In **Service Settings → Build**, set **Root Directory** to `frontend`.
3. In **Variables**, add:
   - `NEXT_PUBLIC_API_URL` = your API public URL from Step 2 (e.g. `https://crayo-api.up.railway.app`)
4. Deploy and wait for the URL (e.g. `https://crayo-web.up.railway.app`).

### Step 4 — Use on your phone
- Open the frontend URL in Safari/Chrome.
- It will call the API URL you set. Try **Fake Text**, **TTS**, **Split**, **Captions**.
- Add to your home screen to install as a PWA.

## Notes
- Free tiers are limited in CPU/RAM. Rendering long videos may take time or fail. Keep demos short (under ~30s).
- TTS uses `espeak-ng` (offline). For humanlike voices, you can later integrate Piper/Coqui or a cloud TTS API.
- Auto-captions (ASR) are not enabled in this minimal build (to keep it light and free). You can paste SRT text, or later add Whisper.
- Backend exposes `/health`, `/tts`, `/fake-text/render`, `/captions/hardburn`, `/video/split-screen`.
- Frontend reads `NEXT_PUBLIC_API_URL` at build-time. If you change the API URL, redeploy the frontend with updated variable.
