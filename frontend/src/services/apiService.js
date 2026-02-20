import axios from 'axios'

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Error handling
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const apiService = {
  // Auth
  login: (email, password) => api.post('/auth/login', { email, password }),
  verify: () => api.get('/auth/verify'),
  
  // Optimization
  optimizePackaging: (product, constraints, objectives) =>
    api.post('/optimize-packaging', { product, constraints, objectives }),
  
  // Scenarios
  simulateScenarios: (product, baseConstraints, scenarios) =>
    api.post('/simulate-scenarios', { product, baseConstraints, scenarios }),
  
  // Materials
  getMaterials: (filters, page) =>
    api.get('/materials', { params: { ...filters, page } }),
  getMaterialDetail: (id) => api.get(`/materials/${id}`),
  
  // Analytics
  getAnalyticsSummary: (period) =>
    api.get('/analytics/summary', { params: { period } }),
  getSustainabilityReport: () => api.get('/sustainability-report'),
  
  // Recommendations
  getRecommendations: (filters) =>
    api.get('/recommendations', { params: filters }),
  
  // Configuration
  getConstraints: () => api.get('/config/constraints'),
  updateConstraints: (constraints) =>
    api.put('/config/constraints', constraints),
  getObjectives: () => api.get('/config/objectives'),
  updateObjectives: (objectives) =>
    api.put('/config/objectives', objectives),
}

export default apiService
