import { useState } from 'react'
import { motion } from 'framer-motion'
import { Search, MapPin, Clock, Users } from 'lucide-react'
import './SearchPanel.css'

export default function SearchPanel({ onSearch }) {
  const [query, setQuery] = useState('')
  const [location, setLocation] = useState('')
  const [timeBudget, setTimeBudget] = useState(60)
  const [userContext, setUserContext] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!query || !location) return
    
    const filters = {
      time_budget_min: timeBudget,
      user_context: userContext || null
    }
    
    onSearch(query, location, filters)
  }

  return (
    <motion.div
      className="search-panel"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3, duration: 0.5 }}
    >
      <form onSubmit={handleSubmit} className="search-form">
        <div className="search-inputs">
          <div className="input-group">
            <MapPin size={20} />
            <input
              type="text"
              placeholder="Где ты сейчас? (например, Keruen, Байтерек)"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              required
            />
          </div>
          
          <div className="input-group">
            <Search size={20} />
            <input
              type="text"
              placeholder="Что хочешь найти? (например, кофе с розетками)"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              required
            />
          </div>
        </div>

        <div className="filters">
          <div className="filter-group">
            <Clock size={16} />
            <label>Время (мин):</label>
            <input
              type="range"
              min="15"
              max="180"
              step="15"
              value={timeBudget}
              onChange={(e) => setTimeBudget(Number(e.target.value))}
            />
            <span>{timeBudget}</span>
          </div>

          <div className="filter-group">
            <Users size={16} />
            <select
              value={userContext}
              onChange={(e) => setUserContext(e.target.value)}
            >
              <option value="">Контекст</option>
              <option value="tourist">Турист</option>
              <option value="local">Местный</option>
              <option value="with_children">С детьми</option>
              <option value="business">Деловой</option>
            </select>
          </div>
        </div>

        <motion.button
          type="submit"
          className="search-button"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          Найти места
        </motion.button>
      </form>
    </motion.div>
  )
}

