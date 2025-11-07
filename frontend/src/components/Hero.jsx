import { motion } from 'framer-motion'
import './Hero.css'

export default function Hero() {
  return (
    <motion.div 
      className="hero"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.8 }}
    >
      <motion.h1
        className="hero-title"
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.2, duration: 0.6 }}
      >
        AstanaWalk AI
      </motion.h1>
      <motion.p
        className="hero-subtitle"
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.4, duration: 0.6 }}
      >
        ИИ-гид, который знает каждый уголок Астаны
      </motion.p>
    </motion.div>
  )
}

