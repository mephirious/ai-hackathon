import { useEffect, useRef } from 'react'
import { MapContainer, TileLayer, Marker, Popup, CircleMarker } from 'react-leaflet'
import { Icon } from 'leaflet'
import 'leaflet/dist/leaflet.css'
import './MapView.css'

const userIcon = new Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34]
})

const poiIcon = new Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-blue.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34]
})

export default function MapView({ userLocation, poiList, recommendations }) {
  const mapRef = useRef(null)

  const parseCoords = (coords) => {
    if (!coords || !Array.isArray(coords)) return null
    const lat = typeof coords[0] === 'string' ? parseFloat(coords[0]) : coords[0]
    const lon = typeof coords[1] === 'string' ? parseFloat(coords[1]) : coords[1]
    if (isNaN(lat) || isNaN(lon)) return null
    return [lat, lon]
  }

  const validLocation = parseCoords(userLocation)

  useEffect(() => {
    if (mapRef.current && validLocation) {
      mapRef.current.setView(validLocation, 15)
    }
  }, [validLocation])

  if (!validLocation) return null

  const recommendationPOIs = recommendations?.map(r => {
    const poi = poiList?.find(p => p.name === r.poi_name)
    return poi
  }).filter(Boolean) || []

  return (
    <div className="map-container">
      <MapContainer
        ref={mapRef}
        center={validLocation}
        zoom={15}
        style={{ height: '100%', width: '100%', borderRadius: '16px' }}
      >
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        />
        
        <Marker position={validLocation} icon={userIcon}>
          <Popup>
            <strong style={{ color: '#ff00aa' }}>Ты здесь</strong>
          </Popup>
        </Marker>

        {recommendationPOIs.map((poi, idx) => {
          const poiLat = typeof poi.lat === 'string' ? parseFloat(poi.lat) : poi.lat
          const poiLon = typeof poi.lon === 'string' ? parseFloat(poi.lon) : poi.lon
          if (isNaN(poiLat) || isNaN(poiLon)) return null
          return (
            <CircleMarker
              key={`rec-${idx}`}
              center={[poiLat, poiLon]}
              radius={10}
              pathOptions={{ color: '#00d4ff', fillColor: '#00d4ff', fillOpacity: 0.8 }}
            >
              <Popup>
                <div style={{ color: '#000' }}>
                  <strong>{poi.name}</strong><br />
                  {poi.distance_km.toFixed(2)} км · {poi.walk_time_min} мин
                </div>
              </Popup>
            </CircleMarker>
          )
        })}

        {poiList?.map((poi, idx) => {
          if (recommendationPOIs.find(r => r.name === poi.name)) return null
          const poiLat = typeof poi.lat === 'string' ? parseFloat(poi.lat) : poi.lat
          const poiLon = typeof poi.lon === 'string' ? parseFloat(poi.lon) : poi.lon
          if (isNaN(poiLat) || isNaN(poiLon)) return null
          return (
            <Marker key={idx} position={[poiLat, poiLon]} icon={poiIcon}>
              <Popup>
                <div style={{ color: '#000' }}>
                  <strong>{poi.name}</strong><br />
                  {poi.distance_km.toFixed(2)} км
                </div>
              </Popup>
            </Marker>
          )
        })}
      </MapContainer>
    </div>
  )
}

