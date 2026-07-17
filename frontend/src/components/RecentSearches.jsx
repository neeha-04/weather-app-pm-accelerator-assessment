import { useEffect, useState } from 'react'

const STORAGE_KEY = 'weather-app-recent-searches'
const MAX_RECENT = 6

export function addRecentSearch(location) {
  const existing = getRecentSearches().filter((l) => l.toLowerCase() !== location.toLowerCase())
  const updated = [location, ...existing].slice(0, MAX_RECENT)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(updated))
  return updated
}

export function getRecentSearches() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
  } catch {
    return []
  }
}

export default function RecentSearches({ onSelect }) {
  const [recent, setRecent] = useState([])

  useEffect(() => {
    setRecent(getRecentSearches())
  }, [])

  // Re-read whenever a new search happens elsewhere in the app
  useEffect(() => {
    const interval = setInterval(() => setRecent(getRecentSearches()), 1000)
    return () => clearInterval(interval)
  }, [])

  if (recent.length === 0) return null

  return (
    <div className="recent-searches">
      <span className="recent-label">Recent:</span>
      {recent.map((loc) => (
        <button key={loc} className="recent-chip" onClick={() => onSelect(loc)}>
          {loc}
        </button>
      ))}
    </div>
  )
}
