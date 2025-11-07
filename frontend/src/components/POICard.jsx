import { motion } from 'framer-motion'
import { MapPin, Clock, Phone } from 'lucide-react'
import './POICard.css'

export default function POICard({ poi }) {
  return (
    <motion.div
      className="poi-card"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.02, x: 5 }}
      transition={{ duration: 0.3 }}
    >
      <div className="poi-header">
        <h4>{poi.name}</h4>
        <div className="poi-distance">
          {poi.distance_km.toFixed(2)} км · {poi.walk_time_min} мин
        </div>
      </div>
      
      {poi.description && (
        <p className="poi-description">{poi.description}</p>
      )}
      
      <div className="poi-details">
        {poi.address && (
          <div className="poi-detail">
            <MapPin size={14} />
            <span>{poi.address}</span>
          </div>
        )}
        
        {poi.hours && (
          <div className="poi-detail">
            <Clock size={14} />
            <span>{poi.hours}</span>
          </div>
        )}
        
        {poi.phone && (
          <div className="poi-detail">
            <Phone size={14} />
            <span>{poi.phone}</span>
          </div>
        )}
      </div>
    </motion.div>
  )
}

