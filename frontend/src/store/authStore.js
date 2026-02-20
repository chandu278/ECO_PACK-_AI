import { create } from 'zustand'

// Auth Store
export const useAuthStore = create((set) => ({
  token: localStorage.getItem('auth_token') || null,
  user: localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user')) : null,
  
  setAuth: (token, user) => {
    localStorage.setItem('auth_token', token)
    localStorage.setItem('user', JSON.stringify(user))
    set({ token, user })
  },
  
  logout: () => {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user')
    set({ token: null, user: null })
  },
  
  checkAuth: async () => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      // Verify token is still valid
      try {
        // const response = await api.verifyToken(token)
        // if (!response.valid) {
        //   set({ token: null, user: null })
        // }
      } catch (error) {
        localStorage.removeItem('auth_token')
        set({ token: null, user: null })
      }
    }
  }
}))

// Optimization Store
export const useOptimizationStore = create((set, get) => ({
  currentProduct: null,
  constraints: {},
  objectives: {},
  recommendations: [],
  isLoading: false,
  
  setProduct: (product) => set({ currentProduct: product }),
  setConstraints: (constraints) => set({ constraints }),
  setObjectives: (objectives) => set({ objectives }),
  setRecommendations: (recommendations) => set({ recommendations }),
  setIsLoading: (isLoading) => set({ isLoading }),
  
  runOptimization: async (product, constraints, objectives) => {
    set({ isLoading: true })
    try {
      // Call API
      // const response = await api.optimize(product, constraints, objectives)
      // set({ recommendations: response.recommendations })
    } catch (error) {
      console.error('Optimization error:', error)
    } finally {
      set({ isLoading: false })
    }
  }
}))

// Analytics Store
export const useAnalyticsStore = create((set) => ({
  analytics: null,
  sustainabilityReport: null,
  isLoading: false,
  
  fetchAnalytics: async (period) => {
    set({ isLoading: true })
    try {
      // const response = await api.getAnalytics(period)
      // set({ analytics: response })
    } finally {
      set({ isLoading: false })
    }
  },
  
  fetchSustainabilityReport: async () => {
    set({ isLoading: true })
    try {
      // const response = await api.getSustainabilityReport()
      // set({ sustainabilityReport: response })
    } finally {
      set({ isLoading: false })
    }
  }
}))
