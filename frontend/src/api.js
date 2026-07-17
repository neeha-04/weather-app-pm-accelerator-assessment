// All calls to the Flask backend live here so components stay clean.
// Locally this falls back to your Flask dev server. When deployed (e.g. Vercel),
// set VITE_API_URL in the frontend's environment variables to your live backend URL.
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api'

async function handle(res) {
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data.error || `Request failed with status ${res.status}`)
  }
  return data
}

export function getWeather(location, units = 'metric') {
  return fetch(`${BASE_URL}/weather?location=${encodeURIComponent(location)}&units=${units}`).then(handle)
}

export function getWeatherByCoords(lat, lon, units = 'metric') {
  return fetch(`${BASE_URL}/weather/by-coords?lat=${lat}&lon=${lon}&units=${units}`).then(handle)
}

export function getAirQuality(lat, lon) {
  return fetch(`${BASE_URL}/air-quality?lat=${lat}&lon=${lon}`).then(handle)
}

export function createRecord(payload) {
  return fetch(`${BASE_URL}/records`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).then(handle)
}

export function listRecords() {
  return fetch(`${BASE_URL}/records`).then(handle)
}

export function updateRecord(id, payload) {
  return fetch(`${BASE_URL}/records/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).then(handle)
}

export function deleteRecord(id) {
  return fetch(`${BASE_URL}/records/${id}`, { method: 'DELETE' }).then(handle)
}

export function exportUrl(format) {
  return `${BASE_URL}/records/export?format=${format}`
}

export function getLocationInfo(location) {
  return fetch(`${BASE_URL}/integrations/location-info?location=${encodeURIComponent(location)}`).then(handle)
}

