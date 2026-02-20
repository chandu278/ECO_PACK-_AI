import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import './index.css'

// Layouts
import MainLayout from './layouts/MainLayout'

// Pages
import DashboardPage from './pages/Dashboard'
import OptimizationPage from './pages/Optimization'
import RecommendationsPage from './pages/Recommendations'
import ScenarioSimulationPage from './pages/ScenarioSimulation'
import AnalyticsPage from './pages/Analytics'
import SustainabilityReportPage from './pages/SustainabilityReport'
import SettingsPage from './pages/Settings'
import LoginPage from './pages/Login'

// Store
import { useAuthStore } from './store/authStore'

function App() {
  const { token, checkAuth } = useAuthStore()
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    checkAuth()
    setIsLoading(false)
  }, [checkAuth])

  if (isLoading) {
    return <div className="flex items-center justify-center h-screen"><p>Loading...</p></div>
  }

  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Toaster />
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        
        {token ? (
          <Route element={<MainLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/optimize" element={<OptimizationPage />} />
            <Route path="/recommendations" element={<RecommendationsPage />} />
            <Route path="/scenarios" element={<ScenarioSimulationPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/sustainability" element={<SustainabilityReportPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/" element={<Navigate to="/dashboard" />} />
          </Route>
        ) : (
          <Route path="*" element={<Navigate to="/login" />} />
        )}
      </Routes>
    </Router>
  )
}

export default App
