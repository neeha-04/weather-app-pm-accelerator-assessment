# Weather App — Full Stack Technical Assessment

**Author:** Neeharika Shakthivelan
**Built for:** PM Accelerator — AI Engineer Intern Technical Assessment (Tech Assessment #1 + #2, Full Stack)

A weather app that lets a user look up current weather and a 5-day forecast
for any location (city, zip/postal code, landmark, or GPS coordinates),
save/read/update/delete date-ranged weather lookups in a database, and
export that data to JSON, CSV, XML, Markdown, or PDF.

## Stack
- **Frontend:** React (Vite) — plain JavaScript + HTML/CSS, no Python/Java frameworks
- **Backend:** Python (Flask) — REST API
- **Database:** SQLite
- **Weather data:** OpenWeatherMap (real-time, no static data)
- **Bonus API:** OpenStreetMap Nominatim (free, no key) for location/map info

## Quick start
1. `cd backend` → follow `backend/README.md` to set up and run the API on port 5000
2. `cd frontend` → follow `frontend/README.md` to run the app on port 5173
3. Open `http://localhost:5173` in your browser

## Where each requirement lives
- **1.1 Five-day forecast:** `frontend/src/components/ForecastList.jsx`
- **1.2 Error handling:** `frontend/src/components/ErrorMessage.jsx` + try/catch in `App.jsx`
- **2.1 CRUD:** `backend/app.py` (`/api/records*` routes) + `frontend/src/components/RecordsManager.jsx`
- **2.2 API integration:** `backend/app.py` (`/api/integrations/*` routes)
- **2.3 Data export:** `backend/app.py` (`/api/records/export`)
- **Name + PM Accelerator description:** `frontend/src/components/AboutFooter.jsx`

See the full step-by-step build guide (Word doc) for setup from a blank machine.

## Run everything with ONE command (recommended, no Docker needed)

One-time setup:
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows. Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # then paste your OpenWeatherMap key into it
deactivate
cd ../frontend
npm install
cd ..
npm install                  # installs the tool that runs both servers together
```

Then, every time you want to run the app, from the root `weather-app` folder:
```bash
npm run dev
```
This starts the backend and frontend together in one terminal (color-coded output),
and opens at `http://localhost:5173`. Press `Ctrl+C` once to stop both.

## Running it for real (live URL or one-command local)
See **[DEPLOYMENT.md](./DEPLOYMENT.md)** for:
- Deploying live to **Vercel** (frontend) + **Render** (backend) — reviewers just click a link
- Running everything locally with a single `docker-compose up --build` command
