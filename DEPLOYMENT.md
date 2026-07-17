# Deployment Guide

Two ways for someone reviewing this project to see it running. You can offer either
(or both) in your submission — a live link is the strongest option since it needs
zero setup from the reviewer.

---

## Option 1 (recommended): Deploy live — Backend on Render, Frontend on Vercel

### A. Deploy the backend to Render (free tier)
1. Push your code to GitHub first (see main README).
2. Go to [render.com](https://render.com) → sign up/log in with GitHub.
3. Click **New +** → **Web Service** → connect your `weather-app` repo.
4. Set:
   - **Root Directory:** `backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT` (Render also auto-detects the Procfile)
5. Under **Environment Variables**, add:
   - `OPENWEATHER_API_KEY` = your real key
   - `FRONTEND_URL` = (leave blank for now, fill in after step B)
6. Click **Create Web Service**. Wait for it to build — you'll get a URL like
   `https://weather-app-backend-xxxx.onrender.com`.
7. Test it directly: visit `https://your-backend-url.onrender.com/api/about` in
   your browser — you should see JSON back.

> Free Render services "spin down" after inactivity and take ~30-60 seconds to
> wake up on the next request. That's normal — just a heads up if your first
> request after a while feels slow.

### B. Deploy the frontend to Vercel
1. Go to [vercel.com](https://vercel.com) → sign up/log in with GitHub.
2. Click **Add New** → **Project** → import your `weather-app` repo.
3. Set:
   - **Root Directory:** `frontend`
   - Framework Preset: Vercel auto-detects **Vite** — leave build settings as default
     (`npm run build`, output directory `dist`)
4. Under **Environment Variables**, add:
   - `VITE_API_URL` = `https://your-backend-url.onrender.com/api` (the URL from step A)
5. Click **Deploy**. You'll get a live URL like `https://weather-app-xxxx.vercel.app`.

### C. Connect the two
Go back to Render → your backend service → Environment → set `FRONTEND_URL` to
your real Vercel URL (e.g. `https://weather-app-xxxx.vercel.app`) → save (this
redeploys automatically). This lets the backend accept requests from your live
frontend (CORS).

**Done.** Share the Vercel URL in your submission — that's the one link a
reviewer needs, no commands at all.

---

## Option 2: One-command local run with Docker

For reviewers who'd rather run it on their own machine. Requires only
[Docker Desktop](https://www.docker.com/products/docker-desktop/) installed —
no Node.js or Python needed.

```bash
git clone https://github.com/YOUR_USERNAME/weather-app-tech-assessment.git
cd weather-app-tech-assessment
cp backend/.env.example backend/.env      # then paste your OpenWeatherMap key into it
docker-compose up --build
```

Then open **http://localhost:5173** in a browser.

That's the entire setup — one `docker-compose up --build` command builds and
starts both the backend and frontend together.

---

## Which should you put in your submission?

Put the **live Vercel URL** front and center (fastest for the reviewer), and
mention in your README that `docker-compose up --build` also runs it locally
in one command as a backup option.
