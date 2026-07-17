# Weather App – PM Accelerator Technical Assessment

**Candidate:** Neeharika Shakthivelan

This project was developed as part of the **PM Accelerator AI Engineer Intern Technical Assessment**.

It is a full-stack weather application that combines a React frontend with a Flask backend to retrieve live weather information, store weather records, and perform CRUD operations using a SQLite database.

---

# Features Implemented

## Frontend

- Search weather by:
  - City
  - Zip / Postal Code
  - GPS Coordinates
  - Landmark / Place
- Current weather display
- 5-Day Weather Forecast
- Air Quality Index (AQI)
- Dynamic weather backgrounds
- Error handling for invalid locations and API failures
- Responsive user interface

---

## Backend

- Flask REST API
- SQLite database
- Complete CRUD operations
  - Create weather records
  - Read saved records
  - Update records
  - Delete records
- Location validation
- Geocoding support
- OpenWeatherMap API integration
- Air Quality API integration
- Export weather records
- REST API endpoints

---

# Tech Stack

### Frontend

- React.js
- Vite
- CSS
- Axios
- Framer Motion

### Backend

- Python
- Flask
- SQLite
- SQLAlchemy

### APIs

- OpenWeatherMap Weather API
- OpenWeatherMap Air Pollution API
- OpenStreetMap Nominatim API

---

# Project Structure

```
weather-app
│
├── backend
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── Procfile
│   └── .env.example
│
├── frontend
│   ├── src
│   ├── package.json
│   └── vite.config.js
│
├── package.json
├── docker-compose.yml
├── DEPLOYMENT.md
└── README.md
```

---

# How to Run

## 1. Clone the Repository

```bash
git clone https://github.com/neeha-04/weather-app-pm-accelerator-assessment.git

cd weather-app-pm-accelerator-assessment
```

---

## 2. Backend Setup

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and add your OpenWeatherMap API key.

Run the backend:

```bash
python app.py
```

Backend runs at:

```
http://localhost:5000
```

---

## 3. Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend runs at:

```
http://localhost:5173
```

---

# Run Both Frontend and Backend Together

From the project root:

```bash
npm install

npm run dev
```

This command starts both the Flask backend and React frontend simultaneously using Concurrently, with the backend running on **http://localhost:5000** and the frontend on **http://localhost:5173**. This matches your project's configured startup process. :contentReference[oaicite:2]{index=2}

---

# API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/weather | Current weather & forecast |
| GET | /api/air-quality | Air Quality Index |
| GET | /api/records | Read saved records |
| POST | /api/records | Create record |
| PUT | /api/records/{id} | Update record |
| DELETE | /api/records/{id} | Delete record |

---

# Assessment Requirements Covered

✔ Live weather retrieval

✔ Weather forecast

✔ CRUD operations

✔ Database persistence

✔ REST API

✔ Error handling

✔ Location validation

✔ Air Quality API integration

✔ Data export

✔ Responsive frontend

---

# Author

**Neeharika Shakthivelan**

PM Accelerator AI Engineer Intern Technical Assessment
