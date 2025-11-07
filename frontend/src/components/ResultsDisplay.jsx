import { motion } from 'framer-motion'
import { MapPin, Clock, Info } from 'lucide-react'
import RecommendationCard from './RecommendationCard'
import POICard from './POICard'
import './ResultsDisplay.css'

export default function ResultsDisplay({ recommendations, poiList }) {
  return (
    <div className="results-display">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h2 className="section-title">Рекомендации гида</h2>
        
        <div className="recommendations-list">
          {recommendations && recommendations.length > 0 ? (
            recommendations.map((rec, idx) => (
              <RecommendationCard key={idx} recommendation={rec} index={idx} />
            ))
          ) : (
            <div className="empty-state">Рекомендации не найдены</div>
          )}
        </div>
      </motion.div>

      {poiList && poiList.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="poi-section"
        >
          <h2 className="section-title">Ближайшие места</h2>
          <div className="poi-list">
            {poiList.map((poi, idx) => (
              <POICard key={idx} poi={poi} />
            ))}
          </div>
        </motion.div>
      )}
    </div>
  )
}

