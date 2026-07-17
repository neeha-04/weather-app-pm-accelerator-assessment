# Weather App — Backend (Tech Assessment #2)

Flask REST API with SQLite persistence, real-time weather data, full CRUD,
data export, and a bonus map/location-info integration.

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then paste your OpenWeatherMap key into .env
python app.py
```

Server runs at `http://localhost:5000`.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/weather?location=` | Current weather + 5-day forecast |
| GET | `/api/weather/by-coords?lat=&lon=` | Weather for GPS coordinates |
| POST | `/api/records` | Create a saved lookup (location + date range) |
| GET | `/api/records` | List all saved lookups |
| GET | `/api/records/<id>` | Read one lookup |
| PUT | `/api/records/<id>` | Update a lookup |
| DELETE | `/api/records/<id>` | Delete a lookup |
| GET | `/api/records/export?format=json\|csv\|xml\|markdown\|pdf` | Export all records |
| GET | `/api/integrations/location-info?location=` | Free map/POI data (OpenStreetMap) |
| GET | `/api/integrations/youtube?location=` | Optional, needs `YOUTUBE_API_KEY` |
| GET | `/api/about` | Developer + PM Accelerator info |
