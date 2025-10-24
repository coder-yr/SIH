import axios from 'axios';
import { API_BASE_URL } from '../config';

export interface MLStatusResponse {
  status: 'available' | 'unavailable' | 'error';
  message: string;
  details?: {
    basic_model_loaded: boolean;
    enhanced_model_loaded: boolean;
    models_directory: string | null;
    available: boolean;
  };
}

export class MLService {
  private static instance: MLService;
  private baseUrl: string;

  private constructor() {
    this.baseUrl = API_BASE_URL;
  }

  public static getInstance(): MLService {
    if (!MLService.instance) {
      MLService.instance = new MLService();
    }
    return MLService.instance;
  }

  async getMLStatus(): Promise<MLStatusResponse> {
    try {
      const response = await axios.get(`${this.baseUrl}/risk/ml/status`);
      return response.data;
    } catch (error: any) {
      console.error('ML status check error:', error);
      return {
        status: 'error',
        message: error.response?.data?.detail || 'Failed to check ML status'
      };
    }
  }
}

export const mlService = MLService.getInstance();
export default mlService;
