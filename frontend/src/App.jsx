import { useState } from 'react'
import LocationForm from './components/LocationForm'
import WeatherCard from './components/WeatherCard'
import ForecastList from './components/ForecastList'
import ErrorMessage from './components/ErrorMessage'
import RecordsManager from './components/RecordsManager'
import AboutFooter from './components/AboutFooter'
import WeatherBackground from './components/WeatherBackground'
import AirQuality from './components/AirQuality'
import RecentSearches, { addRecentSearch } from './components/RecentSearches'
import { getWeather, getWeatherByCoords, getAirQuality } from './api'

export default function App() {
  const [weather, setWeather] = useState(null)
  const [airQuality, setAirQuality] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [units, setUnits] = useState('metric')
  const icon = weather?.current?.icon || ''

const isLightTheme =
  icon.startsWith('01') ||
  icon.startsWith('02') ||
  icon.startsWith('03') ||
  icon.startsWith('04') ||
  icon.startsWith('13') ||
  icon.startsWith('50')

const themeClass = isLightTheme && !icon.endsWith('n')
  ? 'theme-light'
  : 'theme-dark'

  async function runSearch(location, unitsToUse) {
    setLoading(true)
    setError(null)
    try {
      const data = await getWeather(location, unitsToUse)
      setWeather(data)
      addRecentSearch(data.location)
      fetchAirQualityQuietly(data.lat, data.lon)
    } catch (e) {
      setError(e.message)
      setWeather(null)
      setAirQuality(null)
    } finally {
      setLoading(false)
    }
  }

  async function fetchAirQualityQuietly(lat, lon) {
    try {
      const aq = await getAirQuality(lat, lon)
      setAirQuality(aq)
    } catch {
      setAirQuality(null) // non-critical bonus feature, fail silently
    }
  }

  function handleSearch(location) {
    runSearch(location, units)
  }

  function handleToggleUnits() {
    const nextUnits = units === 'metric' ? 'imperial' : 'metric'
    setUnits(nextUnits)
    if (weather) {
      runSearch(weather.location, nextUnits)
    }
  }

  function handleUseCurrentLocation() {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser.')
      return
    }
    setLoading(true)
    setError(null)
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const data = await getWeatherByCoords(pos.coords.latitude, pos.coords.longitude, units)
          setWeather(data)
          addRecentSearch(data.location)
          fetchAirQualityQuietly(data.lat, data.lon)
        } catch (e) {
          setError(e.message)
        } finally {
          setLoading(false)
        }
      },
      () => {
        setError('Could not get your current location. Please allow location access, or search manually.')
        setLoading(false)
      }
    )
  }

  return (
    <>
      <WeatherBackground icon={weather?.current?.icon} />
      <div className={`app ${themeClass}`}>
        <header>
          <h1>🌤️ Weather App</h1>
          <p className="subtitle">Real-time weather, 5-day forecast &amp; saved lookups</p>
        </header>

        <LocationForm
          onSearch={handleSearch}
          onUseCurrentLocation={handleUseCurrentLocation}
          loading={loading}
        />

        <RecentSearches onSelect={handleSearch} />

        <ErrorMessage message={error} />

        {weather && (
          <>
            <WeatherCard
              location={weather.location}
              current={weather.current}
              unitSymbol={weather.unit_symbol}
              units={units}
              onToggleUnits={handleToggleUnits}
            />
            <AirQuality data={airQuality} />
            <ForecastList forecast={weather.forecast} unitSymbol={weather.unit_symbol} />
          </>
        )}

        <RecordsManager />

        <AboutFooter />
      </div>
    </>
  )
}
