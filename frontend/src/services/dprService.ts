import axios from 'axios';
import { API_BASE_URL } from '../config';

interface DPRUploadResponse {
  documentId: string;
  status: string;
  message?: string;
}

interface DPRAnalysisResult {
  documentId: string;
  status: string;
  analysis: {
    projectInfo: {
      title: string;
      type: string;
      location: string;
      totalCost: number;
      durationMonths: number;
    };
    riskScores: Array<{
      category: string;
      score: number;
      trend?: 'up' | 'down' | 'stable';
    }>;
    riskFactors: Array<{
      description: string;
      severity: 'low' | 'medium' | 'high';
      mitigation: string;
    }>;
    recommendations: Array<{
      category: string;
      priority: 'low' | 'medium' | 'high';
      recommendation: string;
      confidence: number;
    }>;
  };
}

export const dprService = {
  // Upload DPR document
  async uploadDPR(file: File): Promise<DPRUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    const token = localStorage.getItem('token');
    const response = await axios.post(`${API_BASE_URL}/dpr/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    
    return response.data;
  },

  // Get DPR analysis
  async getDPRAnalysis(documentId: string): Promise<DPRAnalysisResult> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/analyze/${documentId}` , {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Get DPR analysis status
  async getAnalysisStatus(documentId: string): Promise<{ status: string }> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/status/${documentId}`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Get all analyzed DPRs
  async getAnalyzedDPRs(): Promise<Array<{
    id: string;
    title: string;
    uploadDate: string;
    status: string;
    overallRisk: number;
  }>> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/documents`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Get DPR analysis history
  async getAnalysisHistory(documentId: string): Promise<Array<{
    timestamp: string;
    riskScore: number;
    analyzedSections: string[];
  }>> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/history/${documentId}`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Download analysis report
  async downloadReport(documentId: string, format: 'pdf' | 'csv' = 'pdf'): Promise<Blob> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/report/${documentId}`, {
      params: { format },
      responseType: 'blob',
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Get similar DPRs for comparison
  async findSimilarDPRs(documentId: string): Promise<Array<{
    id: string;
    title: string;
    similarityScore: number;
    riskScore: number;
  }>> {
    const token = localStorage.getItem('token');
    const response = await axios.get(`${API_BASE_URL}/dpr/similar/${documentId}`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
    return response.data;
  },

  // Submit feedback on analysis
  async submitFeedback(
    documentId: string, 
    feedback: {
      accuracy: number;
      comments?: string;
      riskAssessmentCorrect?: boolean;
    }
  ): Promise<{ success: boolean }> {
    const token = localStorage.getItem('token');
    const response = await axios.post(
      `${API_BASE_URL}/dpr/feedback/${documentId}`, 
      feedback,
      {
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
      }
    );
    return response.data;
  }
};

export default dprService;
