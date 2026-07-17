import { motion } from "framer-motion";

export default function ForecastList({
  forecast,
  unitSymbol = "°C",
}) {
  if (!forecast || forecast.length === 0) return null;

  return (
    <motion.div
      className="forecast-grid glass"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.8 }}
    >
      {forecast.map((day, index) => (
        <motion.div
          className="forecast-card glass"
          key={day.date}
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{
            delay: index * 0.1,
            duration: 0.5,
          }}
          whileHover={{
            y: -8,
            scale: 1.05,
          }}
        >
          <div className="forecast-date">
            {new Date(day.date).toLocaleDateString(undefined, {
              weekday: "short",
              month: "short",
              day: "numeric",
            })}
          </div>

          <img
            src={`https://openweathermap.org/img/wn/${day.icon}@2x.png`}
            alt={day.description}
          />

          <div className="forecast-temp">
            {Math.round(day.temp_max)}
            {unitSymbol}
          </div>

          <div className="forecast-low">
            {Math.round(day.temp_min)}
            {unitSymbol}
          </div>

          <div className="forecast-desc">
            {day.description}
          </div>
        </motion.div>
      ))}
    </motion.div>
  );
}