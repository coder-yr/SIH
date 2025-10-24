// Re-export all types from slices for easier importing
export type { AuthState, User } from './authSlice'
export type { DPRState, DPRDocument, DPRAnalysis, RiskAssessment } from './dprSlice'  
export type { UIState, Notification } from './uiSlice'

// Root state type
export interface RootState {
  auth: any
  dpr: any
  ui: any
}