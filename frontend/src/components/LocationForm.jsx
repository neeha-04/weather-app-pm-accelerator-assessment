import { useState } from "react";
import { motion } from "framer-motion";
import { FiSearch, FiMapPin } from "react-icons/fi";

export default function LocationForm({
  onSearch,
  onUseCurrentLocation,
  loading,
}) {
  const [input, setInput] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    if (!input.trim()) return;

    onSearch(input.trim());
  }

  return (
    <motion.form
      className="location-form glass"
      onSubmit={handleSubmit}
      initial={{ opacity: 0, y: -25 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
    >
      <div className="search-box">
        <FiSearch className="search-icon" />

        <input
          type="text"
          placeholder="Search city, ZIP, landmark or latitude,longitude..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          aria-label="Location"
        />
      </div>

      <button type="submit" disabled={loading}>
        {loading ? "Loading..." : "Search"}
      </button>

      <button
        type="button"
        className="secondary location-btn"
        onClick={onUseCurrentLocation}
        disabled={loading}
      >
        <FiMapPin />
        Current Location
      </button>
    </motion.form>
  );
}