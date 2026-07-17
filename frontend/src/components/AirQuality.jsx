const AQI_COLORS = {
  1: '#22c55e', // Good
  2: '#84cc16', // Fair
  3: '#eab308', // Moderate
  4: '#f97316', // Poor
  5: '#ef4444', // Very Poor
}

export default function AirQuality({ data }) {
  if (!data) return null
  return (
    <div className="aqi-card">
      <div className="aqi-badge" style={{ background: AQI_COLORS[data.aqi] || '#94a3b8' }}>
        {data.aqi}
      </div>
      <div>
        <div className="aqi-label">Air Quality: {data.label}</div>
        <div className="aqi-sub">PM2.5: {data.components.pm2_5?.toFixed(1)} µg/m³ · PM10: {data.components.pm10?.toFixed(1)} µg/m³</div>
      </div>
    </div>
  )
}
