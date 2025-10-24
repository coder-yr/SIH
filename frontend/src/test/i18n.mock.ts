import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

i18n.use(initReactI18next).init({
  lng: 'en',
  fallbackLng: 'en',
  ns: ['translations'],
  defaultNS: 'translations',
  debug: false,
  interpolation: {
    escapeValue: false,
  },
  resources: {
    en: {
      translations: {
        'dashboard.welcome': 'Welcome to DPR Assessment System',
        'dashboard.totalDocuments': 'Total Documents',
        'dashboard.pendingAnalysis': 'Pending Analysis',
        'dashboard.completedAnalysis': 'Completed Analysis',
        'dashboard.highRiskProjects': 'High Risk Projects',
        'dashboard.recentUploads': 'Recent Uploads',
        'dashboard.analysisOverview': 'Analysis Overview'
      }
    }
  }
})

export default i18n