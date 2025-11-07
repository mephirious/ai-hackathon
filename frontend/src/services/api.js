import axios from 'axios'

const API_BASE = '/api'

export async function searchRecommendations(query, location, filters = {}) {
  try {
    const response = await axios.post(`${API_BASE}/recommend`, {
      query,
      location_text: location,
      max_distance_km: 3.0,
      time_budget_min: filters.time_budget_min || null,
      user_context: filters.user_context || null,
      categories: filters.categories || []
    })

    return response.data
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

