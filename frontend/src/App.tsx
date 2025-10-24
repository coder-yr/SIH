import React from 'react'
import { Routes, Route } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

// Pages
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import Upload from './pages/Upload'
import Analysis from './pages/Analysis'
import AnalysisPage from './pages/AnalysisPage'
import AnalysisTestPage from './pages/AnalysisTestPage'
import RiskAnalysisPage from './pages/RiskAnalysisPage'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

// Components
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import ProtectedRoute from './components/ProtectedRoute'

// Styles
import './App.css'

function App() {
  const { t } = useTranslation()

  return (
    <div className="app">
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/*"
          element={
            <ProtectedRoute>
              <div className="app-layout">
                <Navbar />
                <div className="app-body">
                  <Sidebar />
                  <main className="main-content">
                    <Routes>
                      <Route path="/" element={<Dashboard />} />
                      <Route path="/dashboard" element={<Dashboard />} />
                      <Route path="/upload" element={<Upload />} />
                      <Route path="/analysis/:id" element={<AnalysisPage />} />
                      <Route path="/risk-analysis/:id" element={<RiskAnalysisPage />} />
                      <Route path="/analysis-old/:id" element={<Analysis />} />
                      <Route path="/analysis-test" element={<AnalysisTestPage />} />
                      <Route path="/reports" element={<Reports />} />
                      <Route path="/settings" element={<Settings />} />
                    </Routes>
                  </main>
                </div>
              </div>
            </ProtectedRoute>
          }
        />
      </Routes>
    </div>
  )
}

export default App
