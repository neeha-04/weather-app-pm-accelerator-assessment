# Weather App — PM Accelerator Technical Assessment

Built by **Neeharika Shakthivelan** for the PM Accelerator AI Engineer Intern Technical Assessment (Full Stack: Tech Assessment #1 + #2).

## 🔗 Live App
**https://weather-app-pm-accelerator-assessment-1.onrender.com**

This is the only link you need to open — it's the full working app (frontend + backend connected). The backend runs separately behind the scenes at its own Render service, but it's not something you need to visit directly.

> Note: hosted on Render's free tier. If the app has been idle, the first request may take 30–60 seconds while the backend spins back up.

---

## About PM Accelerator

PM Accelerator is a product management professional development company that helps aspiring and current product managers break into and grow in the field. Its programs include an interview bootcamp and certification, an AI product management bootcamp where participants build a real AI product alongside engineers, data scientists, and designers, and ongoing "power skills" training for working PMs.

🔗 [PM Accelerator on LinkedIn](https://www.linkedin.com/school/pmaccelerator/)

---

## What this project does

A full-stack weather app where a user can:

- Search weather by **city, ZIP/postal code, landmark, or GPS coordinates**
- Get weather for their **current location** (browser geolocation)
- View **current conditions** (temperature, feels-like, humidity, wind, sunrise/sunset, condition icon)
- View a **5-day forecast** in a clear list/grid layout
- **Save weather lookups** to a database for a location + date range (Create)
- **View** all previously saved lookups (Read)
- **Edit** a saved lookup (Update)
- **Delete** a saved lookup (Delete)
- **Export** saved records as **JSON, CSV, XML, Markdown, or PDF**
- See graceful **error handling** for invalid locations, bad date ranges, or failed API calls

Bonus/optional integrations built into the backend: air quality data, a location-info lookup (approximate point of interest / map data), and a YouTube search endpoint for videos about the searched location.

---

## Tech Stack

**Frontend**
- React (Vite)
- Vanilla CSS
- `framer-motion` (animations)
- `react-icons`

**Backend**
- Python / Flask
- `flask-cors`
- SQLite (file-based database, no separate DB server needed)
- `reportlab` (PDF export)
- OpenWeatherMap API (current weather + forecast)

**Deployment**
- Frontend: Render (Static Site)
- Backend: Render (Web Service)

---

## Project Structure

```
weather-app/
├── frontend/               # React (Vite) app
│   ├── src/
│   │   ├── components/     # WeatherCard, ForecastList, LocationForm,
│   │   │                   # RecordsManager (CRUD + export UI), RecentSearches,
│   │   │                   # ErrorMessage, AboutFooter, WeatherBackground, AirQuality
│   │   ├── api.js          # all fetch calls to the Flask backend
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   └── package.json
│
├── backend/                 # Flask API
│   ├── app.py               # all routes: weather, records CRUD, export, integrations
│   ├── requirements.txt
│   └── .env                 # NOT committed — see setup below
│
└── README.md
```

---

## Running Locally

### Prerequisites
- Node.js (v18+) and npm
- Python 3.10+
- A free [OpenWeatherMap API key](https://openweathermap.org/api) (takes ~10–15 min to activate after signup)

### 1. Clone the repo
```bash
git clone https://github.com/neeha-04/weather-app-pm-accelerator-assessment.git
cd weather-app-pm-accelerator-assessment
```

### 2. Backend setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

Create a `.env` file in `backend/` with:
```
OPENWEATHER_API_KEY=your_key_here
YOUTUBE_API_KEY=your_key_here   # optional bonus feature, can be left blank
FRONTEND_URL=http://localhost:5173
```

Run the backend:
```bash
flask --app app run --debug
# or: python app.py
```
The API will be available at `http://localhost:5000`.

### 3. Frontend setup
Open a new terminal:
```bash
cd frontend
npm install
```

Create a `.env` file in `frontend/` (optional for local dev — defaults to `localhost:5000/api` already):
```
VITE_API_URL=http://localhost:5000/api
```

Run the frontend:
```bash
npm run dev
```
The app will be available at `http://localhost:5173`.

---

## Environment Variables Reference

| Variable | Where | Required | Purpose |
|---|---|---|---|
| `OPENWEATHER_API_KEY` | backend | Yes | Fetches current weather + 5-day forecast |
| `YOUTUBE_API_KEY` | backend | No | Enables optional YouTube video lookup for a location |
| `FRONTEND_URL` | backend | Yes (prod) | Allows CORS requests from the deployed frontend domain |
| `VITE_API_URL` | frontend | Yes (prod) | Points the frontend at the deployed backend's `/api` base URL |

---

## API Endpoints (Backend)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/weather?location=` | Current weather + 5-day forecast by location name |
| GET | `/api/weather/by-coords?lat=&lon=` | Current weather + forecast by GPS coordinates |
| GET | `/api/air-quality?lat=&lon=` | Air quality data for a coordinate |
| POST | `/api/records` | Create a saved weather/location record (validates location + date range) |
| GET | `/api/records` | List all saved records |
| GET | `/api/records/<id>` | Get a single saved record |
| PUT | `/api/records/<id>` | Update a saved record |
| DELETE | `/api/records/<id>` | Delete a saved record |
| GET | `/api/records/export?format=` | Export all records (`json`, `csv`, `xml`, `markdown`, or `pdf`) |
| GET | `/api/integrations/location-info?location=` | Approximate map/point-of-interest data for a location |
| GET | `/api/integrations/youtube?location=` | YouTube videos related to a location (requires `YOUTUBE_API_KEY`) |

---

## Error Handling

- Invalid or unrecognized location → clear user-facing error message, no app crash
- Missing/invalid date ranges when saving a record → validated before hitting the database
- Backend/API failures (e.g. OpenWeatherMap down or rate-limited) → caught and surfaced as a friendly error, not a raw stack trace
- Missing `OPENWEATHER_API_KEY` → backend returns a descriptive setup error instead of failing silently

---

## Responsive Design

The layout uses relative units, flex/grid layouts, and breakpoints in the CSS so the app adapts across desktop, tablet, and mobile screen widths. Built with a web-first approach per the assessment requirements.

---

## Demo Video

📹 [Demo video link here] — 1–2 minute walkthrough of the code and the live app.

---

## Submission Notes

- Repository is public.
- This README covers setup instructions and a description of what was built, per the assessment requirements.
- Live links are provided at the top of this file.
