import { createSlice, PayloadAction } from '@reduxjs/toolkit'

export interface DPRDocument {
  id: string
  title: string
  description?: string
  file_name: string
  file_size: number
  project_type: string
  state: string
  district?: string
  estimated_cost?: number
  status: string
  priority: string
  created_at: string
  analysis_score?: number
}

export interface DPRAnalysis {
  id: string
  document_id: string
  completeness_score: number
  technical_feasibility_score: number
  compliance_score: number
  overall_score: number
  missing_sections: string[]
  inconsistencies: Array<{
    type: string
    description: string
    severity: string
    location: string
  }>
  recommendations: string[]
  created_at: string
}

export interface RiskAssessment {
  id: string
  document_id: string
  cost_overrun_risk: number
  timeline_delay_risk: number
  environmental_risk: number
  resource_shortage_risk: number
  technical_risk: number
  overall_risk_score: number
  risk_category: string
  created_at: string
}

export interface DPRState {
  documents: DPRDocument[]
  currentDocument: DPRDocument | null
  currentAnalysis: DPRAnalysis | null
  currentRiskAssessment: RiskAssessment | null
  uploading: boolean
  analyzing: boolean
  loading: boolean
  error: string | null
  totalDocuments: number
  uploadProgress: number
}

const initialState: DPRState = {
  documents: [],
  currentDocument: null,
  currentAnalysis: null,
  currentRiskAssessment: null,
  uploading: false,
  analyzing: false,
  loading: false,
  error: null,
  totalDocuments: 0,
  uploadProgress: 0,
}

const dprSlice = createSlice({
  name: 'dpr',
  initialState,
  reducers: {
    // Document management
    setDocuments: (state, action: PayloadAction<DPRDocument[]>) => {
      state.documents = action.payload
    },
    addDocument: (state, action: PayloadAction<DPRDocument>) => {
      state.documents.unshift(action.payload)
      state.totalDocuments += 1
    },
    updateDocument: (state, action: PayloadAction<DPRDocument>) => {
      const index = state.documents.findIndex(doc => doc.id === action.payload.id)
      if (index !== -1) {
        state.documents[index] = action.payload
      }
    },
    setCurrentDocument: (state, action: PayloadAction<DPRDocument | null>) => {
      state.currentDocument = action.payload
    },
    
    // Upload states
    uploadStart: (state) => {
      state.uploading = true
      state.uploadProgress = 0
      state.error = null
    },
    uploadProgress: (state, action: PayloadAction<number>) => {
      state.uploadProgress = action.payload
    },
    uploadSuccess: (state, action: PayloadAction<DPRDocument>) => {
      state.uploading = false
      state.uploadProgress = 100
      state.documents.unshift(action.payload)
      state.currentDocument = action.payload
      state.error = null
    },
    uploadFailure: (state, action: PayloadAction<string>) => {
      state.uploading = false
      state.uploadProgress = 0
      state.error = action.payload
    },
    
    // Analysis states
    analysisStart: (state) => {
      state.analyzing = true
      state.error = null
    },
    analysisSuccess: (state, action: PayloadAction<DPRAnalysis>) => {
      state.analyzing = false
      state.currentAnalysis = action.payload
      state.error = null
      
      // Update document status
      if (state.currentDocument && state.currentDocument.id === action.payload.document_id) {
        state.currentDocument.status = 'analyzed'
        state.currentDocument.analysis_score = action.payload.overall_score
      }
    },
    analysisFailure: (state, action: PayloadAction<string>) => {
      state.analyzing = false
      state.error = action.payload
    },
    setCurrentAnalysis: (state, action: PayloadAction<DPRAnalysis | null>) => {
      state.currentAnalysis = action.payload
    },
    
    // Risk assessment
    setCurrentRiskAssessment: (state, action: PayloadAction<RiskAssessment | null>) => {
      state.currentRiskAssessment = action.payload
    },
    
    // Loading and error states
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload
    },
    clearError: (state) => {
      state.error = null
    },
    
    // Statistics
    setTotalDocuments: (state, action: PayloadAction<number>) => {
      state.totalDocuments = action.payload
    },
    
    // Reset states
    resetUploadState: (state) => {
      state.uploading = false
      state.uploadProgress = 0
      state.error = null
    },
    resetCurrentDocument: (state) => {
      state.currentDocument = null
      state.currentAnalysis = null
      state.currentRiskAssessment = null
    },
  },
})

export const {
  setDocuments,
  addDocument,
  updateDocument,
  setCurrentDocument,
  uploadStart,
  uploadProgress,
  uploadSuccess,
  uploadFailure,
  analysisStart,
  analysisSuccess,
  analysisFailure,
  setCurrentAnalysis,
  setCurrentRiskAssessment,
  setLoading,
  setError,
  clearError,
  setTotalDocuments,
  resetUploadState,
  resetCurrentDocument,
} = dprSlice.actions

export default dprSlice.reducer