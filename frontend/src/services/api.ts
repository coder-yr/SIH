import { DPRDocument, DPRAnalysis, RiskAssessment } from '../store/dprSlice';
import { API_BASE_URL, UPLOAD_BASE_URL } from '../config';

const API_URL = API_BASE_URL;
const UPLOAD_URL = UPLOAD_BASE_URL;

// API response interfaces
interface ApiResponse {
  success?: boolean;
  message?: string;
}

interface DocumentResponse extends ApiResponse {
  document?: DPRDocument;
  document_id?: string; // Backend returns this
  file_name?: string;
  file_size?: number;
  extracted_info?: any;
  status?: string;
}

interface DocumentsResponse extends ApiResponse {
  documents?: DPRDocument[];
  total?: number;
}

interface AnalysisResponse extends ApiResponse {
  document_id: string;
  status: string;
  results?: {
    completeness_score: number;
    technical_feasibility_score: number;
    compliance_score: number;
    overall_score: number;
    missing_sections: string[];
    inconsistencies: any[];
    recommendations: string[];
  };
  error?: string;
}

interface RiskAssessmentResponse extends ApiResponse {
  risk_assessment?: RiskAssessment;
}

// Helper function for API calls
async function apiCall<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem('token');
  
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };

  try {
    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => null);
      throw new Error(errorData?.detail || `API error: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error(`API Error (${endpoint}):`, error);
    throw error;
  }
}

// Document API functions
export const DocumentApi = {
  getAll: () => apiCall<DocumentsResponse>('/documents/'),
  
  getById: (id: string) => apiCall<DocumentResponse>(`/documents/${id}`),
  
  upload: async (formData: FormData, onProgress?: (progress: number) => void) => {
    const token = localStorage.getItem('token');
    
    return new Promise<DocumentResponse>((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      
  xhr.open('POST', `${UPLOAD_URL}/dpr/upload`);
      
      if (token) {
        xhr.setRequestHeader('Authorization', `Bearer ${token}`);
      }
      
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable && onProgress) {
          const progress = Math.round((event.loaded / event.total) * 100);
          onProgress(progress);
        }
      };
      
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(JSON.parse(xhr.responseText));
        } else {
          reject(new Error(`Upload failed: ${xhr.status} ${xhr.statusText}`));
        }
      };
      
      xhr.onerror = () => {
        reject(new Error('Network error during upload'));
      };
      
      xhr.send(formData);
    });
  }
};

// Analysis API functions
export const AnalysisApi = {
  getStatus: (documentId: string): Promise<AnalysisResponse> => 
    apiCall<AnalysisResponse>(`/analysis/status/${documentId}`),
  
  startAnalysis: (documentId: string): Promise<AnalysisResponse> => 
    apiCall<AnalysisResponse>(`/analysis/start/${documentId}`, {
      method: 'POST'
    })
};

// Risk assessment API functions
export const RiskApi = {
  getAssessment: (documentId: string): Promise<RiskAssessmentResponse> => 
    apiCall<RiskAssessmentResponse>(`/risk/assessment/${documentId}`)
};

// Authentication API functions
export const AuthApi = {
  login: (credentials: { email: string; password: string }) => 
    apiCall<{ access_token: string; token_type: string; user: any }>('/login/access-token', {
      method: 'POST',
      body: JSON.stringify(credentials)
    })
};

export default {
  DocumentApi,
  AnalysisApi,
  RiskApi,
  AuthApi
};