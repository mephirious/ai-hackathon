import { motion } from 'framer-motion'
import { MapPin, Clock, Lightbulb, Route } from 'lucide-react'
import './RecommendationCard.css'

export default function RecommendationCard({ recommendation, index }) {
  const { poi_name, distance_km, walk_time_min, motivation, plan_of_action, estimated_visit_min, sources } = recommendation

  return (
    <motion.div
      className="recommendation-card"
      initial={{ opacity: 0, x: -30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.15, duration: 0.5 }}
      whileHover={{ scale: 1.02, y: -5 }}
    >
      <div className="card-header">
        <h3 className="poi-name">{poi_name}</h3>
        <div className="distance-info">
          <MapPin size={16} />
          <span>{distance_km.toFixed(2)} км</span>
          <Clock size={16} />
          <span>{walk_time_min} мин пешком</span>
        </div>
      </div>

      <div className="card-content">
        <div className="info-item">
          <Lightbulb size={18} />
          <div>
            <strong>Почему:</strong> {motivation}
          </div>
        </div>

        <div className="info-item">
          <Route size={18} />
          <div>
            <strong>Что делать:</strong> {plan_of_action}
          </div>
        </div>

        <div className="time-estimate">
          <Clock size={16} />
          <span>Время визита: ~{estimated_visit_min} мин</span>
        </div>
      </div>

      {sources && sources.length > 0 && (
        <div className="card-sources">
          {sources.map((source, idx) => (
            <span key={idx} className="source-tag">{source}</span>
          ))}
        </div>
      )}
    </motion.div>
  )
}

