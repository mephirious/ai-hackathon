import { motion } from 'framer-motion'
import './SkeletonLoader.css'

export default function SkeletonLoader() {
  return (
    <motion.div
      className="skeleton-container"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
    >
      <div className="skeleton-layout">
        <div className="skeleton-side">
          {[1, 2, 3].map((i) => (
            <motion.div
              key={i}
              className="skeleton-card"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
            >
              <div className="skeleton-line skeleton-title" />
              <div className="skeleton-line skeleton-text" />
              <div className="skeleton-line skeleton-text short" />
            </motion.div>
          ))}
        </div>
        <motion.div
          className="skeleton-map"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
        />
      </div>
    </motion.div>
  )
}

