import { useState } from 'react'
import { motion } from 'framer-motion'
import Hero from './components/Hero'
import SearchPanel from './components/SearchPanel'
import ResultsDisplay from './components/ResultsDisplay'
import MapView from './components/MapView'
import SkeletonLoader from './components/SkeletonLoader'
import { searchRecommendations } from './services/api'
import './App.css'

function App() {
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [userLocation, setUserLocation] = useState(null)

  const handleSearch = async (query, location, filters) => {
    setLoading(true)
    try {
      const data = await searchRecommendations(query, location, filters)
      setResults(data)
      if (data.user_location && Array.isArray(data.user_location)) {
        setUserLocation(data.user_location)
      }
    } catch (error) {
      console.error('Search error:', error)
      setResults(null)
      setUserLocation(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <Hero />
      <div className="container">
        <SearchPanel onSearch={handleSearch} />
        
        {loading && <SkeletonLoader />}
        
        {results && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="results-container"
          >
            <div className="results-layout">
              <ResultsDisplay recommendations={results.recommendations} poiList={results.nearby_poi} />
              <MapView 
                userLocation={results.user_location}
                poiList={results.nearby_poi}
                recommendations={results.recommendations}
              />
            </div>
          </motion.div>
        )}
      </div>
    </div>
  )
}

export default App

