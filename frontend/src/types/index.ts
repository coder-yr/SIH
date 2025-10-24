export interface User {
  id: string;
  username: string;
  email: string;
  role: 'admin' | 'analyst' | 'viewer';
  department: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  error: string | null;
}

export interface DPRDocument {
  id: string;
  title: string;
  description: string;
  uploadedBy: string;
  uploadedAt: string;
  status: 'pending' | 'completed' | 'in_progress';
  riskLevel: 'low' | 'medium' | 'high';
  score?: number;
  analysis?: AnalysisResult;
}

export interface AnalysisResult {
  id: string;
  documentId: string;
  completeness: number;
  qualityScore: number;
  riskFactors: string[];
  recommendations: string[];
  createdAt: string;
}

export interface DPRState {
  documents: DPRDocument[];
  currentDocument: DPRDocument | null;
  analysis: AnalysisResult | null;
  isLoading: boolean;
  error: string | null;
}

export interface UIState {
  sidebarOpen: boolean;
  theme: 'light' | 'dark';
  language: 'en' | 'hi' | 'as';
}

export interface RootState {
  auth: AuthState;
  dpr: DPRState;
  ui: UIState;
}