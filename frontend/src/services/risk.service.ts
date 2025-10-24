import axios from 'axios';
import { API_BASE_URL } from '../config';

// Updated to match backend API structure
export interface RiskAnalysisInput {
    document_id: string;
    content: string;
}

export interface RiskFactor {
    category: string;
    weight: number;
    score: number;
    description: string;
}

export interface RiskAnalysisResponse {
    document_id: string;
    risk_score: number;
    risk_level: string;
    risk_factors: RiskFactor[];
    recommendations: string[];
    analysis_date: string;
}

// Legacy interface for backward compatibility
export interface RiskInput {
    document_id: string;
    data: {
        cost_overrun: number;
        technical_complexity: number;
        environmental_impact: number;
        resource_availability: number;
        regulatory_compliance: number;
    };
}

export const RiskService = {
    // New method matching backend API
    async analyzeRisk(input: RiskAnalysisInput): Promise<RiskAnalysisResponse> {
        try {
            const response = await axios.post(`${API_BASE_URL}/risk`, input, {
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            return response.data;
        } catch (error: any) {
            console.error('Risk analysis error:', error);
            throw new Error(error.response?.data?.detail || 'Failed to perform risk analysis');
        }
    },
    
    // Legacy method for backward compatibility
    async calculateRisk(input: RiskInput): Promise<RiskAnalysisResponse> {
        try {
            // Convert legacy format to new format if needed
            const newInput: RiskAnalysisInput = {
                document_id: input.document_id,
                content: JSON.stringify(input.data),
            };
            return await this.analyzeRisk(newInput);
        } catch (error: any) {
            throw new Error(error.response?.data?.detail || 'Failed to calculate risk');
        }
    }
};