import { motion } from "framer-motion";

function formatTime(unixSeconds, timezoneOffsetSeconds) {
  const localMs = (unixSeconds + timezoneOffsetSeconds) * 1000;
  const d = new Date(localMs);
  let hours = d.getUTCHours();
  const minutes = d.getUTCMinutes().toString().padStart(2, "0");
  const ampm = hours >= 12 ? "PM" : "AM";
  hours = hours % 12 || 12;
  return `${hours}:${minutes} ${ampm}`;
}

export default function WeatherCard({
  location,
  current,
  unitSymbol,
  units,
  onToggleUnits,
}) {
  if (!current) return null;

  return (
    <motion.div
      className="weather-card glass"
      initial={{ opacity: 0, y: 40 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      whileHover={{
        y: -8,
        scale: 1.02,
      }}
    >
      <div className="weather-card-top">
        <h2>{location}</h2>

        <button className="unit-toggle" onClick={onToggleUnits}>
          {units === "metric" ? "°C" : "°F"} ⇄
        </button>
      </div>

      <div className="weather-main">
        <img
          src={`https://openweathermap.org/img/wn/${current.icon}@2x.png`}
          alt={current.description}
        />

        <div className="temp">
          {Math.round(current.temp)}
          {unitSymbol}
        </div>
      </div>

      <p className="description">{current.description}</p>

      <div className="details">
        <span>
          Feels like {Math.round(current.feels_like)}
          {unitSymbol}
        </span>

        <span>Humidity {current.humidity}%</span>

        <span>
          Wind {current.wind_speed} {units === "metric" ? "m/s" : "mph"}
        </span>
      </div>

      {current.sunrise && current.sunset && (
        <div className="sun-times">
          <span>
            🌅 Sunrise{" "}
            {formatTime(current.sunrise, current.timezone_offset)}
          </span>

          <span>
            🌇 Sunset{" "}
            {formatTime(current.sunset, current.timezone_offset)}
          </span>
        </div>
      )}
    </motion.div>
  );
}