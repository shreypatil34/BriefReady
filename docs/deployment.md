# Deployment Guide (Vercel Frontend + Render Backend)

## Current Deployment Status
- **Status:** Verified locally end-to-end (FastAPI + Vite + Pytest + Playwright). Not yet deployed to live cloud URLs.
- **Live URLs:** _Pending deployment_

---

## 1. Deploy Backend on Render

A Render blueprint is included at [render.yaml](../render.yaml).

1. Push the repository to GitHub (ensure `.env` is NOT committed; `.gitignore` excludes it).
2. In Render, choose **New + -> Blueprint** (or **Web Service**) and select the `BriefReady` repository.
3. Configure service settings (if creating manually):
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/health`
4. Set Environment Variables in Render:
   - `NVIDIA_API_KEY`: `<your server-side NVIDIA API key>` (optional; omit or set `NVIDIA_DEMO_MODE=true` for Sample Mode)
   - `NVIDIA_MODEL`: `meta/llama-3.1-8b-instruct`
   - `NVIDIA_BASE_URL`: `https://api.nvidia.com/v1`
   - `CORS_ORIGINS`: `https://<your-vercel-app>.vercel.app`
5. Deploy and verify `https://<your-render-service>.onrender.com/health`.

---

## 2. Deploy Frontend on Vercel

An SPA rewrite config is included at [frontend/vercel.json](../frontend/vercel.json).

1. In Vercel, import the `BriefReady` repository.
2. Set **Root Directory** to `frontend`.
3. Verify build settings:
   - **Framework Preset:** Vite
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
4. Set Environment Variable in Vercel:
   - `VITE_API_BASE_URL`: `https://<your-render-service>.onrender.com`
5. Deploy, then copy the resulting Vercel URL into Render's `CORS_ORIGINS` environment variable and redeploy/restart the Render service if needed.
