import { createSlice, PayloadAction } from '@reduxjs/toolkit'

export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  timestamp: number
  duration?: number
}

export interface UIState {
  // Theme and appearance
  darkMode: boolean
  language: string
  
  // Navigation
  sidebarOpen: boolean
  currentPage: string
  
  // Loading states
  globalLoading: boolean
  
  // Notifications
  notifications: Notification[]
  
  // Modals and dialogs
  activeModal: string | null
  modalData: any
  
  // Search and filters
  searchQuery: string
  activeFilters: Record<string, any>
  
  // Dashboard state
  dashboardStats: {
    totalDocuments: number
    pendingAnalysis: number
    completedAnalysis: number
    highRiskProjects: number
  }
  
  // Table and list states
  paginationPage: number
  itemsPerPage: number
  sortField: string
  sortDirection: 'asc' | 'desc'
}

const initialState: UIState = {
  darkMode: false,
  language: localStorage.getItem('language') || 'en',
  sidebarOpen: true,
  currentPage: 'dashboard',
  globalLoading: false,
  notifications: [],
  activeModal: null,
  modalData: null,
  searchQuery: '',
  activeFilters: {},
  dashboardStats: {
    totalDocuments: 0,
    pendingAnalysis: 0,
    completedAnalysis: 0,
    highRiskProjects: 0,
  },
  paginationPage: 1,
  itemsPerPage: 50,
  sortField: 'created_at',
  sortDirection: 'desc',
}

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    // Theme and appearance
    setDarkMode: (state, action: PayloadAction<boolean>) => {
      state.darkMode = action.payload
    },
    setLanguage: (state, action: PayloadAction<string>) => {
      state.language = action.payload
      localStorage.setItem('language', action.payload)
    },
    
    // Navigation
    setSidebarOpen: (state, action: PayloadAction<boolean>) => {
      state.sidebarOpen = action.payload
    },
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen
    },
    setCurrentPage: (state, action: PayloadAction<string>) => {
      state.currentPage = action.payload
    },
    
    // Loading states
    setGlobalLoading: (state, action: PayloadAction<boolean>) => {
      state.globalLoading = action.payload
    },
    
    // Notifications
    addNotification: (state, action: PayloadAction<Omit<Notification, 'id' | 'timestamp'>>) => {
      const notification: Notification = {
        ...action.payload,
        id: Date.now().toString(),
        timestamp: Date.now(),
      }
      state.notifications.push(notification)
    },
    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(n => n.id !== action.payload)
    },
    clearNotifications: (state) => {
      state.notifications = []
    },
    
    // Modals and dialogs
    openModal: (state, action: PayloadAction<{ modal: string; data?: any }>) => {
      state.activeModal = action.payload.modal
      state.modalData = action.payload.data || null
    },
    closeModal: (state) => {
      state.activeModal = null
      state.modalData = null
    },
    
    // Search and filters
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload
    },
    setFilter: (state, action: PayloadAction<{ key: string; value: any }>) => {
      state.activeFilters[action.payload.key] = action.payload.value
    },
    removeFilter: (state, action: PayloadAction<string>) => {
      delete state.activeFilters[action.payload]
    },
    clearFilters: (state) => {
      state.activeFilters = {}
    },
    
    // Dashboard stats
    setDashboardStats: (state, action: PayloadAction<Partial<UIState['dashboardStats']>>) => {
      state.dashboardStats = { ...state.dashboardStats, ...action.payload }
    },
    
    // Table and list states
    setPaginationPage: (state, action: PayloadAction<number>) => {
      state.paginationPage = action.payload
    },
    setItemsPerPage: (state, action: PayloadAction<number>) => {
      state.itemsPerPage = action.payload
    },
    setSortField: (state, action: PayloadAction<string>) => {
      state.sortField = action.payload
    },
    setSortDirection: (state, action: PayloadAction<'asc' | 'desc'>) => {
      state.sortDirection = action.payload
    },
    toggleSortDirection: (state) => {
      state.sortDirection = state.sortDirection === 'asc' ? 'desc' : 'asc'
    },
    
    // Utility actions
    showSuccess: (state, action: PayloadAction<string>) => {
      const notification: Notification = {
        id: Date.now().toString(),
        type: 'success',
        message: action.payload,
        timestamp: Date.now(),
        duration: 5000,
      }
      state.notifications.push(notification)
    },
    showError: (state, action: PayloadAction<string>) => {
      const notification: Notification = {
        id: Date.now().toString(),
        type: 'error',
        message: action.payload,
        timestamp: Date.now(),
        duration: 7000,
      }
      state.notifications.push(notification)
    },
    showWarning: (state, action: PayloadAction<string>) => {
      const notification: Notification = {
        id: Date.now().toString(),
        type: 'warning',
        message: action.payload,
        timestamp: Date.now(),
        duration: 6000,
      }
      state.notifications.push(notification)
    },
    showInfo: (state, action: PayloadAction<string>) => {
      const notification: Notification = {
        id: Date.now().toString(),
        type: 'info',
        message: action.payload,
        timestamp: Date.now(),
        duration: 4000,
      }
      state.notifications.push(notification)
    },
  },
})

export const {
  setDarkMode,
  setLanguage,
  setSidebarOpen,
  toggleSidebar,
  setCurrentPage,
  setGlobalLoading,
  addNotification,
  removeNotification,
  clearNotifications,
  openModal,
  closeModal,
  setSearchQuery,
  setFilter,
  removeFilter,
  clearFilters,
  setDashboardStats,
  setPaginationPage,
  setItemsPerPage,
  setSortField,
  setSortDirection,
  toggleSortDirection,
  showSuccess,
  showError,
  showWarning,
  showInfo,
} = uiSlice.actions

export default uiSlice.reducer