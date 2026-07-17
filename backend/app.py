"""
Weather App - Backend (Tech Assessment #2)
Author: Neeharika Shakthivelan

A Flask REST API that:
- Fetches real-time current weather + 5-day forecast from OpenWeatherMap
- Validates and geocodes locations (Zip/Postal Code, City, Landmark, GPS coords)
- Performs full CRUD on saved weather lookups (SQLite database)
- Exports saved records to JSON, CSV, XML, Markdown, and PDF
- Integrates a bonus API (OpenStreetMap Nominatim - free, no key needed) for
  location/point-of-interest data, plus an optional YouTube search link
"""

import os
import csv
import io
import json
import sqlite3
from datetime import datetime, date, timedelta
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

import requests
from flask import Flask, request, jsonify, Response, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable, PageBreak,
)


load_dotenv()

app = Flask(__name__)

# Allow your local dev frontend + your deployed Vercel frontend to call this API.
# Add your real Vercel URL to FRONTEND_URL once you've deployed the frontend.
FRONTEND_URL = os.getenv("FRONTEND_URL", "")
allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
if FRONTEND_URL:
    allowed_origins.append(FRONTEND_URL)
CORS(app, origins=allowed_origins)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")  # optional, bonus feature
DB_PATH = os.path.join(os.path.dirname(__file__), "weather.db")


# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_query TEXT NOT NULL,
            resolved_name TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            weather_data TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def geocode_location(query):
    """
    Turns a Zip Code / City / Landmark / Town / 'lat,lon' string into
    coordinates + a clean display name, using OpenWeatherMap's geocoding API.
    Returns None if the location can't be resolved (fuzzy match still allowed
    since OpenWeatherMap's geo API already does partial/fuzzy matching).
    """
    query = query.strip()

    if not OPENWEATHER_API_KEY:
        return None

    # Case 1: user typed raw GPS coordinates "12.34, 56.78"
    if "," in query:
        parts = query.split(",")
        if len(parts) == 2:
            try:
                lat, lon = float(parts[0].strip()), float(parts[1].strip())
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    return {"name": f"{lat}, {lon}", "lat": lat, "lon": lon}
            except ValueError:
                pass  # not GPS coords, fall through

            # Case 2: explicit "zip,COUNTRYCODE" e.g. "560001,IN" or "10001,US"
            zip_part, country_part = parts[0].strip(), parts[1].strip().upper()
            if zip_part.isdigit() and len(country_part) == 2 and country_part.isalpha():
                geo = _try_zip(zip_part, country_part)
                if geo:
                    return geo

    # Case 3: bare digits with no country given - e.g. "560001" (Indian PIN),
    # "10001" (US ZIP). OpenWeatherMap's zip API *requires* a country code,
    # so we guess based on digit length, then fall back through a short list.
    cleaned = query.replace(" ", "")
    if cleaned.isdigit() and 4 <= len(cleaned) <= 10:
        guesses = []
        if len(cleaned) == 6:
            guesses = ["IN", "US"]          # 6-digit: India first
        elif len(cleaned) == 5:
            guesses = ["US", "IN"]          # 5-digit: US first
        else:
            guesses = []
        for cc in guesses + ["GB", "CA", "AU", "DE", "FR"]:
            geo = _try_zip(cleaned, cc)
            if geo:
                return geo

    # Case 4: City / Town / Landmark - direct geocoding (fuzzy by nature)
    resp = requests.get(
        "http://api.openweathermap.org/geo/1.0/direct",
        params={"q": query, "limit": 1, "appid": OPENWEATHER_API_KEY},
        timeout=10,
    )
    if resp.ok:
        results = resp.json()
        if results:
            r = results[0]
            name = r.get("name")
            state = r.get("state")
            country = r.get("country")
            label = ", ".join([p for p in [name, state, country] if p])
            return {"name": label, "lat": r["lat"], "lon": r["lon"]}

    return None


def _try_zip(zip_code, country_code):
    """Helper: attempt OpenWeatherMap's zip lookup for one country code."""
    resp = requests.get(
        "http://api.openweathermap.org/geo/1.0/zip",
        params={"zip": f"{zip_code},{country_code}", "appid": OPENWEATHER_API_KEY},
        timeout=10,
    )
    if resp.ok:
        data = resp.json()
        if "lat" in data:
            return {"name": f"{data.get('name')}, {data.get('country')}",
                     "lat": data["lat"], "lon": data["lon"]}
    return None

    return None


def validate_date_range(start_date, end_date):
    try:
        s = datetime.strptime(start_date, "%Y-%m-%d").date()
        e = datetime.strptime(end_date, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return False, "Dates must be in YYYY-MM-DD format."
    if s > e:
        return False, "Start date cannot be after end date."
    return True, None


def fetch_current_weather(lat, lon, units="metric"):
    resp = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": units},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def fetch_forecast(lat, lon, units="metric"):
    """5-day / 3-hour forecast, condensed down to one entry per day."""
    resp = requests.get(
        "https://api.openweathermap.org/data/2.5/forecast",
        params={"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": units},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()

    daily = {}
    for entry in data.get("list", []):
        day = entry["dt_txt"].split(" ")[0]
        # Prefer the reading closest to midday for a representative snapshot
        hour = entry["dt_txt"].split(" ")[1]
        if day not in daily or hour == "12:00:00":
            daily[day] = entry

    days_sorted = sorted(daily.keys())[:5]
    return [
        {
            "date": d,
            "temp": daily[d]["main"]["temp"],
            "temp_min": daily[d]["main"]["temp_min"],
            "temp_max": daily[d]["main"]["temp_max"],
            "description": daily[d]["weather"][0]["description"],
            "icon": daily[d]["weather"][0]["icon"],
            "humidity": daily[d]["main"]["humidity"],
            "wind_speed": daily[d]["wind"]["speed"],
        }
        for d in days_sorted
    ]


def fetch_air_quality(lat, lon):
    """Free OpenWeatherMap Air Pollution API - no extra key needed."""
    resp = requests.get(
        "https://api.openweathermap.org/data/2.5/air_pollution",
        params={"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY},
        timeout=10,
    )
    resp.raise_for_status()
    item = resp.json()["list"][0]
    aqi = item["main"]["aqi"]  # 1 (Good) to 5 (Very Poor)
    labels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
    return {"aqi": aqi, "label": labels.get(aqi, "Unknown"), "components": item["components"]}


def build_day_range(s_date, e_date, forecast, current):
    """
    Returns one weather entry per calendar day from s_date to e_date
    (inclusive), so a saved record always has a full day-by-day record for
    the whole span the user picked - not just a single snapshot.

    Days that fall inside OpenWeatherMap's free 5-day forecast window use
    the real forecasted high/low/description for that day. Days outside
    that window (free-tier APIs can't give historical data or forecasts
    beyond 5 days) fall back to today's current conditions, clearly marked
    as "estimated" so it's obvious in the exported file which days are
    real forecasts and which are placeholders.
    """
    forecast_by_date = {d["date"]: d for d in forecast}
    days = []
    cur = s_date
    while cur <= e_date:
        key = cur.isoformat()
        if key in forecast_by_date:
            d = forecast_by_date[key]
            days.append({
                "date": key,
                "temp_min": d["temp_min"],
                "temp_max": d["temp_max"],
                "description": d["description"],
                "icon": d["icon"],
                "humidity": d["humidity"],
                "wind_speed": d["wind_speed"],
                "estimated": False,
            })
        else:
            days.append({
                "date": key,
                "temp_min": current["main"].get("temp_min", current["main"]["temp"]),
                "temp_max": current["main"].get("temp_max", current["main"]["temp"]),
                "description": current["weather"][0]["description"],
                "icon": current["weather"][0]["icon"],
                "humidity": current["main"]["humidity"],
                "wind_speed": current["wind"]["speed"],
                "estimated": True,
            })
        cur += timedelta(days=1)
    return days


def get_days(weather_data):
    """Backward-compatible accessor: older saved records only have a
    'forecast' list (which may be empty if the range fell outside the
    5-day window); newer records have a full 'days' list covering every
    date in the saved range."""
    if not isinstance(weather_data, dict):
        return []
    if weather_data.get("days"):
        return weather_data["days"]
    return weather_data.get("forecast", [])


def build_weather_response(geo, current, forecast, units):
    unit_symbol = "°F" if units == "imperial" else "°C"
    return {
        "location": geo["name"],
        "lat": geo["lat"],
        "lon": geo["lon"],
        "units": units,
        "unit_symbol": unit_symbol,
        "current": {
            "temp": current["main"]["temp"],
            "feels_like": current["main"]["feels_like"],
            "humidity": current["main"]["humidity"],
            "wind_speed": current["wind"]["speed"],
            "description": current["weather"][0]["description"],
            "icon": current["weather"][0]["icon"],
            "sunrise": current["sys"]["sunrise"],
            "sunset": current["sys"]["sunset"],
            "timezone_offset": current.get("timezone", 0),
        },
        "forecast": forecast,
    }


# ---------------------------------------------------------------------------
# Weather endpoints (used by both Tech Assessment #1 and #2)
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    return {
        "status": "running",
        "message": "Weather App Backend is Live!",
        "author": "Neeharika Shakthivelan"
    }

@app.route("/api/weather", methods=["GET"])
def get_weather():
    """Current weather + 5-day forecast for a free-text location or 'lat,lon'."""
    location_query = request.args.get("location", "").strip()
    units = request.args.get("units", "metric")
    if units not in ("metric", "imperial"):
        units = "metric"
    if not location_query:
        return jsonify({"error": "Please provide a 'location' query parameter."}), 400

    if not OPENWEATHER_API_KEY:
        return jsonify({"error": "Server is missing OPENWEATHER_API_KEY. Add it to backend/.env"}), 500

    geo = geocode_location(location_query)
    if not geo:
        return jsonify({"error": f"Could not find a location matching '{location_query}'. "
                                  f"Try a city name, a zip/PIN code, 'PIN,COUNTRYCODE' (e.g. 560001,IN), "
                                  f"or 'lat,lon'."}), 404

    try:
        current = fetch_current_weather(geo["lat"], geo["lon"], units)
        forecast = fetch_forecast(geo["lat"], geo["lon"], units)
    except requests.RequestException as e:
        return jsonify({"error": f"Weather service request failed: {e}"}), 502

    return jsonify(build_weather_response(geo, current, forecast, units))


@app.route("/api/weather/by-coords", methods=["GET"])
def get_weather_by_coords():
    """Used for the browser's 'use my current location' geolocation button."""
    lat = request.args.get("lat")
    lon = request.args.get("lon")
    units = request.args.get("units", "metric")
    if units not in ("metric", "imperial"):
        units = "metric"
    if not lat or not lon:
        return jsonify({"error": "lat and lon query params are required."}), 400
    try:
        lat, lon = float(lat), float(lon)
    except ValueError:
        return jsonify({"error": "lat and lon must be numbers."}), 400

    try:
        current = fetch_current_weather(lat, lon, units)
        forecast = fetch_forecast(lat, lon, units)
    except requests.RequestException as e:
        return jsonify({"error": f"Weather service request failed: {e}"}), 502

    geo = {"name": current.get("name") or f"{lat}, {lon}", "lat": lat, "lon": lon}
    return jsonify(build_weather_response(geo, current, forecast, units))


@app.route("/api/air-quality", methods=["GET"])
def air_quality():
    """Bonus feature: Air Quality Index for a lat/lon pair."""
    lat = request.args.get("lat")
    lon = request.args.get("lon")
    if not lat or not lon:
        return jsonify({"error": "lat and lon query params are required."}), 400
    try:
        lat, lon = float(lat), float(lon)
        data = fetch_air_quality(lat, lon)
        return jsonify(data)
    except (ValueError, requests.RequestException) as e:
        return jsonify({"error": f"Could not fetch air quality: {e}"}), 502


# ---------------------------------------------------------------------------
# CRUD endpoints (Tech Assessment #2, section 2.1)
# ---------------------------------------------------------------------------
@app.route("/api/records", methods=["POST"])
def create_record():
    body = request.get_json(force=True, silent=True) or {}
    location_query = body.get("location", "").strip()
    start_date = body.get("start_date", "").strip()
    end_date = body.get("end_date", "").strip()

    if not location_query:
        return jsonify({"error": "location is required."}), 400

    valid, err = validate_date_range(start_date, end_date)
    if not valid:
        return jsonify({"error": err}), 400

    geo = geocode_location(location_query)
    if not geo:
        return jsonify({"error": f"Could not verify location '{location_query}'."}), 404

    try:
        current = fetch_current_weather(geo["lat"], geo["lon"])
        forecast = fetch_forecast(geo["lat"], geo["lon"])
    except requests.RequestException as e:
        return jsonify({"error": f"Weather service request failed: {e}"}), 502

    # Build one weather entry per day across the WHOLE saved range (not just
    # whichever days happen to overlap the 5-day forecast window).
    s_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    e_date = datetime.strptime(end_date, "%Y-%m-%d").date()
    days = build_day_range(s_date, e_date, forecast, current)

    note = None
    if any(d["estimated"] for d in days):
        note = ("Some days in your date range fall outside OpenWeatherMap's free 5-day "
                "forecast window, so those days are estimated using today's current "
                "conditions (marked 'estimated' below) - free-tier APIs can't provide "
                "forecasts beyond 5 days ahead or historical data for past dates.")

    weather_snapshot = {
        "current": {
            "temp": current["main"]["temp"],
            "feels_like": current["main"]["feels_like"],
            "description": current["weather"][0]["description"],
            "humidity": current["main"]["humidity"],
            "wind_speed": current["wind"]["speed"],
        },
        "days": days,
        "forecast": days,
        "note": note,
    }

    now = datetime.utcnow().isoformat()
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO records
           (location_query, resolved_name, latitude, longitude, start_date, end_date,
            weather_data, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (location_query, geo["name"], geo["lat"], geo["lon"], start_date, end_date,
         json.dumps(weather_snapshot), now, now),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"message": "Record created.", "id": new_id}), 201


@app.route("/api/records", methods=["GET"])
def list_records():
    conn = get_db()
    rows = conn.execute("SELECT * FROM records ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([_row_to_dict(r) for r in rows])


@app.route("/api/records/<int:record_id>", methods=["GET"])
def read_record(record_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Record not found."}), 404
    return jsonify(_row_to_dict(row))


@app.route("/api/records/<int:record_id>", methods=["PUT"])
def update_record(record_id):
    body = request.get_json(force=True, silent=True) or {}
    conn = get_db()
    row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Record not found."}), 404

    start_date = body.get("start_date", row["start_date"])
    end_date = body.get("end_date", row["end_date"])
    valid, err = validate_date_range(start_date, end_date)
    if not valid:
        conn.close()
        return jsonify({"error": err}), 400

    location_query = body.get("location", row["location_query"]).strip()
    # Only re-geocode if the location text actually changed
    if location_query != row["location_query"]:
        geo = geocode_location(location_query)
        if not geo:
            conn.close()
            return jsonify({"error": f"Could not verify location '{location_query}'."}), 404
        resolved_name, lat, lon = geo["name"], geo["lat"], geo["lon"]
    else:
        resolved_name, lat, lon = row["resolved_name"], row["latitude"], row["longitude"]

    now = datetime.utcnow().isoformat()
    conn.execute(
        """UPDATE records SET location_query=?, resolved_name=?, latitude=?, longitude=?,
           start_date=?, end_date=?, updated_at=? WHERE id=?""",
        (location_query, resolved_name, lat, lon, start_date, end_date, now, record_id),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Record updated."})


@app.route("/api/records/<int:record_id>", methods=["DELETE"])
def delete_record(record_id):
    conn = get_db()
    row = conn.execute("SELECT id FROM records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Record not found."}), 404
    conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Record deleted."})


def _row_to_dict(row):
    d = dict(row)
    try:
        d["weather_data"] = json.loads(d["weather_data"])
    except (TypeError, json.JSONDecodeError):
        pass
    return d


# ---------------------------------------------------------------------------
# Data export (Tech Assessment #2, section 2.3)
# ---------------------------------------------------------------------------
def _forecast_summary_text(weather_data):
    """Flatten a record's weather_data into a readable one-line-per-day summary."""
    if not weather_data or not isinstance(weather_data, dict):
        return ""
    parts = []
    current = weather_data.get("current")
    if current:
        parts.append(f"Today: {current.get('temp')}°C, {current.get('description')}")
    for day in get_days(weather_data):
        tag = " (estimated)" if day.get("estimated") else ""
        parts.append(f"{day.get('date')}: {day.get('temp_min')}-{day.get('temp_max')}°C, {day.get('description')}{tag}")
    if weather_data.get("note"):
        parts.append(f"Note: {weather_data['note']}")
    return " | ".join(parts)


BRAND = colors.HexColor("#2f6fb0")
BRAND_LIGHT = colors.HexColor("#eaf2fb")
ESTIMATED_TINT = colors.HexColor("#fff6e0")

_styles = getSampleStyleSheet()
_style_title = ParagraphStyle("ReportTitle", parent=_styles["Title"], textColor=BRAND, fontSize=20)
_style_subtitle = ParagraphStyle("ReportSubtitle", parent=_styles["Normal"], textColor=colors.grey, fontSize=9)
_style_record_heading = ParagraphStyle("RecordHeading", parent=_styles["Heading2"], textColor=BRAND, spaceBefore=4, spaceAfter=2)
_style_meta = ParagraphStyle("Meta", parent=_styles["Normal"], textColor=colors.grey, fontSize=8.5, spaceAfter=6)
_style_note = ParagraphStyle("Note", parent=_styles["Italic"], fontSize=8.5, textColor=colors.HexColor("#7a5b00"))
_style_empty = ParagraphStyle("Empty", parent=_styles["Normal"], alignment=TA_CENTER, textColor=colors.grey)


def _pdf_footer(canvas_obj, doc):
    canvas_obj.saveState()
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.setFillColor(colors.grey)
    canvas_obj.drawString(0.75 * inch, 0.5 * inch,
                           "Weather App — PM Accelerator AI Engineer Intern Technical Assessment")
    canvas_obj.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas_obj.setStrokeColor(BRAND_LIGHT)
    canvas_obj.line(0.75 * inch, 0.62 * inch, letter[0] - 0.75 * inch, 0.62 * inch)
    canvas_obj.restoreState()


def _build_pdf_report(buf, rows):
    """Build a properly designed, multi-page PDF report of all saved
    records: branded header, one styled section per record with a
    current-conditions line and a day-by-day table (estimated days
    tinted so they're visually distinct from real forecast days)."""
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        topMargin=0.75 * inch, bottomMargin=0.85 * inch,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        title="Weather App - Saved Records",
    )
    story = []

    story.append(Paragraph("Weather App — Saved Records Report", _style_title))
    story.append(Paragraph(
        f"Generated {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')} · {len(rows)} record(s)",
        _style_subtitle,
    ))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.4, color=BRAND))
    story.append(Spacer(1, 14))

    if not rows:
        story.append(Paragraph("No saved records yet.", _style_empty))

    for idx, r in enumerate(rows):
        wd = r.get("weather_data") or {}
        current = wd.get("current", {}) if isinstance(wd, dict) else {}

        story.append(Paragraph(f"#{r['id']} — {r['resolved_name']}", _style_record_heading))
        story.append(Paragraph(
            f"Range: {r['start_date']} to {r['end_date']} &nbsp;|&nbsp; "
            f"Saved: {r['created_at']} &nbsp;|&nbsp; Updated: {r['updated_at']}",
            _style_meta,
        ))

        if current:
            cur_table = Table(
                [[
                    f"{current.get('temp', '—')}°C",
                    (current.get("description") or "—").title(),
                    f"Feels like {current.get('feels_like', '—')}°C",
                    f"Humidity {current.get('humidity', '—')}%",
                    f"Wind {current.get('wind_speed', '—')} m/s",
                ]],
                colWidths=[0.8 * inch, 1.5 * inch, 1.3 * inch, 1.3 * inch, 1.1 * inch],
            )
            cur_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), BRAND_LIGHT),
                ("TEXTCOLOR", (0, 0), (0, 0), BRAND),
                ("FONTNAME", (0, 0), (0, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("BOX", (0, 0), (-1, -1), 0.5, BRAND),
            ]))
            story.append(cur_table)
            story.append(Spacer(1, 8))

        days = get_days(wd)
        if days:
            header = ["Date", "Low", "High", "Conditions", "Estimated"]
            data = [header]
            for d in days:
                data.append([
                    d.get("date", "—"),
                    f"{d.get('temp_min', '—')}°C",
                    f"{d.get('temp_max', '—')}°C",
                    (d.get("description") or "—").title(),
                    "Yes" if d.get("estimated") else "No",
                ])

            day_table = Table(data, colWidths=[1.1 * inch, 0.75 * inch, 0.75 * inch, 2.1 * inch, 0.9 * inch], repeatRows=1)
            style = [
                ("BACKGROUND", (0, 0), (-1, 0), BRAND),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ALIGN", (1, 0), (2, -1), "CENTER"),
                ("ALIGN", (4, 0), (4, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d6dee6")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
            for row_i, d in enumerate(days, start=1):
                base = ESTIMATED_TINT if d.get("estimated") else (colors.white if row_i % 2 else BRAND_LIGHT)
                style.append(("BACKGROUND", (0, row_i), (-1, row_i), base))
            day_table.setStyle(TableStyle(style))
            story.append(day_table)

        if isinstance(wd, dict) and wd.get("note"):
            story.append(Spacer(1, 4))
            story.append(Paragraph(f"⚠ {wd['note']}", _style_note))

        story.append(Spacer(1, 10))
        if idx < len(rows) - 1:
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#d6dee6")))
            story.append(Spacer(1, 10))

    doc.build(story, onFirstPage=_pdf_footer, onLaterPages=_pdf_footer)
    buf.seek(0)
    return send_file(buf, mimetype="application/pdf", as_attachment=True,
                      download_name="records.pdf")


@app.route("/api/records/export", methods=["GET"])
def export_records():
    fmt = request.args.get("format", "json").lower()
    conn = get_db()
    rows = [_row_to_dict(r) for r in conn.execute("SELECT * FROM records ORDER BY id").fetchall()]
    conn.close()

    if fmt == "json":
        # Already includes full weather_data (current + forecast + note) per record.
        return Response(json.dumps(rows, indent=2), mimetype="application/json",
                         headers={"Content-Disposition": "attachment;filename=records.json"})

    if fmt == "csv":
        # One row per day within each record's saved date range, so the
        # whole start-to-end span is laid out clearly instead of being
        # squashed into a single cell.
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["record_id", "location_query", "resolved_name", "latitude", "longitude",
                          "record_start_date", "record_end_date", "date", "temp_min_c", "temp_max_c",
                          "description", "humidity", "wind_speed", "estimated", "note",
                          "saved_at", "updated_at"])
        for r in rows:
            wd = r.get("weather_data") or {}
            days = get_days(wd)
            note = (wd.get("note") or "") if isinstance(wd, dict) else ""
            if not days:
                writer.writerow([r["id"], r["location_query"], r["resolved_name"], r["latitude"],
                                  r["longitude"], r["start_date"], r["end_date"],
                                  "", "", "", "", "", "", "", note, r["created_at"], r["updated_at"]])
                continue
            for d in days:
                writer.writerow([r["id"], r["location_query"], r["resolved_name"], r["latitude"],
                                  r["longitude"], r["start_date"], r["end_date"], d.get("date"),
                                  d.get("temp_min"), d.get("temp_max"), d.get("description"),
                                  d.get("humidity"), d.get("wind_speed"),
                                  "yes" if d.get("estimated") else "no",
                                  note, r["created_at"], r["updated_at"]])
        return Response(buf.getvalue(), mimetype="text/csv",
                         headers={"Content-Disposition": "attachment;filename=records.csv"})

    if fmt == "xml":
        root = Element("records")
        for r in rows:
            rec_el = SubElement(root, "record", {"id": str(r["id"])})
            for key in ["location_query", "resolved_name", "latitude", "longitude",
                        "start_date", "end_date", "created_at", "updated_at"]:
                child = SubElement(rec_el, key)
                child.text = str(r[key])

            wd = r.get("weather_data") or {}
            weather_el = SubElement(rec_el, "weather")
            if isinstance(wd, dict):
                current = wd.get("current")
                if current:
                    current_el = SubElement(weather_el, "current")
                    for k, v in current.items():
                        c = SubElement(current_el, k)
                        c.text = str(v)
                forecast_el = SubElement(weather_el, "days")
                for day in get_days(wd):
                    day_el = SubElement(forecast_el, "day", {
                        "date": str(day.get("date")),
                        "estimated": "true" if day.get("estimated") else "false",
                    })
                    for k, v in day.items():
                        if k in ("date", "estimated"):
                            continue
                        c = SubElement(day_el, k)
                        c.text = str(v)
                if wd.get("note"):
                    note_el = SubElement(weather_el, "note")
                    note_el.text = wd["note"]

        pretty = minidom.parseString(tostring(root)).toprettyxml(indent="  ")
        return Response(pretty, mimetype="application/xml",
                         headers={"Content-Disposition": "attachment;filename=records.xml"})

    if fmt == "markdown":
        lines = ["# Weather App - Saved Records", ""]
        for r in rows:
            lines.append(f"## #{r['id']} — {r['resolved_name']}")
            lines.append(f"**Date range:** {r['start_date']} to {r['end_date']}  ")
            lines.append(f"**Saved:** {r['created_at']}")
            lines.append("")
            wd = r.get("weather_data") or {}
            current = wd.get("current", {}) if isinstance(wd, dict) else {}
            if current:
                lines.append(f"- **Current:** {current.get('temp')}°C, {current.get('description')}, "
                              f"feels like {current.get('feels_like')}°C, "
                              f"humidity {current.get('humidity')}%, wind {current.get('wind_speed')} m/s")
            days = get_days(wd)
            if days:
                lines.append("")
                lines.append(f"**Day-by-day ({r['start_date']} to {r['end_date']}):**")
                lines.append("")
                lines.append("| Date | Low | High | Conditions | Estimated |")
                lines.append("|---|---|---|---|---|")
                for day in days:
                    lines.append(f"| {day.get('date')} | {day.get('temp_min')}°C | "
                                  f"{day.get('temp_max')}°C | {day.get('description')} | "
                                  f"{'yes' if day.get('estimated') else 'no'} |")
            if isinstance(wd, dict) and wd.get("note"):
                lines.append("")
                lines.append(f"> _{wd['note']}_")
            lines.append("")
            lines.append("---")
            lines.append("")
        return Response("\n".join(lines), mimetype="text/markdown",
                         headers={"Content-Disposition": "attachment;filename=records.md"})

    if fmt == "pdf":
        buf = io.BytesIO()
        return _build_pdf_report(buf, rows)

    return jsonify({"error": "format must be one of: json, csv, xml, markdown, pdf"}), 400


# ---------------------------------------------------------------------------
# Bonus API integration (Tech Assessment #2, section 2.2)
# ---------------------------------------------------------------------------
@app.route("/api/integrations/location-info", methods=["GET"])
def location_info():
    """
    Uses OpenStreetMap's free Nominatim API (no key required) to return
    points-of-interest style detail + a map link for the resolved location.
    """
    location_query = request.args.get("location", "").strip()
    if not location_query:
        return jsonify({"error": "location is required."}), 400

    resp = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": location_query, "format": "json", "limit": 1, "addressdetails": 1},
        headers={"User-Agent": "weather-app-tech-assessment/1.0"},
        timeout=10,
    )
    if not resp.ok or not resp.json():
        return jsonify({"error": "No map data found for that location."}), 404

    place = resp.json()[0]
    lat, lon = place["lat"], place["lon"]
    return jsonify({
        "display_name": place.get("display_name"),
        "lat": lat,
        "lon": lon,
        "map_url": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=13/{lat}/{lon}",
        "type": place.get("type"),
    })


@app.route("/api/integrations/youtube", methods=["GET"])
def youtube_search():
    """Optional: returns YouTube videos about the location, if a key is configured."""
    location_query = request.args.get("location", "").strip()
    if not YOUTUBE_API_KEY:
        return jsonify({"error": "YOUTUBE_API_KEY not configured. This bonus feature is optional."}), 501

    resp = requests.get(
        "https://www.googleapis.com/youtube/v3/search",
        params={
            "part": "snippet", "q": f"{location_query} travel guide",
            "type": "video", "maxResults": 3, "key": YOUTUBE_API_KEY,
        },
        timeout=10,
    )
    if not resp.ok:
        return jsonify({"error": "YouTube API request failed."}), 502

    items = resp.json().get("items", [])
    videos = [{
        "title": it["snippet"]["title"],
        "video_url": f"https://www.youtube.com/watch?v={it['id']['videoId']}",
        "thumbnail": it["snippet"]["thumbnails"]["default"]["url"],
    } for it in items]
    return jsonify(videos)


# ---------------------------------------------------------------------------



if __name__ == "__main__":
    # Locally: python app.py -> http://localhost:5000
    # On Render: gunicorn starts this via the Procfile instead (PORT is set by Render)
    port = int(os.getenv("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
