// Renders a full-page animated background themed to the current weather
// (clear/cloudy/rain/snow/thunderstorm/mist) and time of day (day/night),
// based on the OpenWeatherMap icon code (e.g. "01d", "10n").
export default function WeatherBackground({ icon }) {
  if (!icon) {
    return <div className="weather-bg weather-bg-default" />
  }

  const isNight = icon.endsWith('n')
  const code = icon.slice(0, 2)

  let sceneClass = 'weather-bg-clear-day'
  if (code === '01') sceneClass = isNight ? 'weather-bg-clear-night' : 'weather-bg-clear-day'
  else if (code === '02' || code === '03' || code === '04') sceneClass = isNight ? 'weather-bg-cloudy-night' : 'weather-bg-cloudy-day'
  else if (code === '09' || code === '10') sceneClass = 'weather-bg-rain'
  else if (code === '11') sceneClass = 'weather-bg-storm'
  else if (code === '13') sceneClass = 'weather-bg-snow'
  else if (code === '50') sceneClass = 'weather-bg-mist'

  return (
    <div className={`weather-bg ${sceneClass}`}>
      {sceneClass.includes('clear-day') && (
        <div className="sun">
          <div className="sun-core" />
          <div className="sun-rays" />
        </div>
      )}

      {sceneClass.includes('night') && (
        <div className="stars">
          {Array.from({ length: 40 }).map((_, i) => (
            <span key={i} className="star" style={{
              top: `${Math.random() * 60}%`,
              left: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 4}s`,
            }} />
          ))}
          <div className="moon" />
        </div>
      )}

      {(sceneClass.includes('cloudy') || sceneClass === 'weather-bg-rain' || sceneClass === 'weather-bg-storm') && (
        <>
          <div className="cloud cloud-1" />
          <div className="cloud cloud-2" />
          <div className="cloud cloud-3" />
        </>
      )}

      {(sceneClass === 'weather-bg-rain' || sceneClass === 'weather-bg-storm') && (
        <div className="rain">
          {Array.from({ length: 60 }).map((_, i) => (
            <span key={i} className="raindrop" style={{
              left: `${Math.random() * 100}%`,
              animationDuration: `${0.4 + Math.random() * 0.4}s`,
              animationDelay: `${Math.random() * 2}s`,
            }} />
          ))}
        </div>
      )}

      {sceneClass === 'weather-bg-storm' && <div className="lightning" />}

      {sceneClass === 'weather-bg-snow' && (
        <div className="snow">
          {Array.from({ length: 50 }).map((_, i) => (
            <span key={i} className="snowflake" style={{
              left: `${Math.random() * 100}%`,
              animationDuration: `${4 + Math.random() * 4}s`,
              animationDelay: `${Math.random() * 5}s`,
              opacity: 0.4 + Math.random() * 0.6,
            }}>❄</span>
          ))}
        </div>
      )}

      {sceneClass === 'weather-bg-mist' && (
        <>
          <div className="mist-layer mist-layer-1" />
          <div className="mist-layer mist-layer-2" />
        </>
      )}
    </div>
  )
}
