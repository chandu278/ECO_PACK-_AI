import axios from 'axios'

// Use environment variable if available, otherwise use local backend
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000/api'
const API_KEY = import.meta.env.VITE_API_KEY || 'your-secret-key-change-this'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000, // 10 second timeout
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': API_KEY
  }
})

export const api = {
  // Health check
  async checkHealth() {
    try {
      const response = await apiClient.get('/health')
      return response.data
    } catch (error) {
      console.error('Health check failed:', error)
      return null
    }
  },

  // Product endpoints
  async inputProduct(productData) {
    try {
      const response = await apiClient.post('/product/input', {
        product_id: productData.product_id || `PROD-${Date.now()}`,
        category: productData.category,
        weight: productData.weight,
        strength: productData.strength,
        biodegradability: productData.biodegradability,
        recyclability: productData.recyclability,
        fragility_index: productData.fragility_index,
        volume_cm3: productData.volume_cm3,
        temperature_sensitivity: productData.temperature_sensitivity,
        moisture_sensitivity: productData.moisture_sensitivity,
        required_protection_level: productData.required_protection_level,
      })
      return response.data
    } catch (error) {
      console.error('Error inputting product:', error)
      throw error
    }
  },

  // Recommendation endpoints
  async getMaterialRecommendations(productId, options = {}) {
    try {
      const response = await apiClient.post('/recommend/material', {
        product_id: productId,
        constraints: options.constraints || {},
        objectives: options.objectives || {},
        logistics_context: options.logistics_context || {},
      })
      return response.data
    } catch (error) {
      console.error('Error getting recommendations:', error)
      throw error
    }
  },

  // Environmental score
  async getEnvironmentalScore(productId, material) {
    try {
      const response = await apiClient.post('/score/environmental', {
        product_id: productId,
        material: material
      })
      return response.data
    } catch (error) {
      console.error('Error getting environmental score:', error)
      throw error
    }
  },

  // History
  async getHistory(productId) {
    try {
      const response = await apiClient.get(`/history/${productId}`)
      return response.data
    } catch (error) {
      console.error('Error getting history:', error)
      throw error
    }
  },

  // Get all products/history
  async getAllHistory() {
    try {
      const response = await apiClient.get('/history/all')
      return response.data
    } catch (error) {
      console.error('Error getting all history:', error)
      throw error
    }
  }
}

export default apiClient
