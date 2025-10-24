import axios from 'axios';
import { API_BASE_URL } from '../config';

// Updated to match backend API structure
export interface ComplianceAnalysisInput {
    document_id: string;
    content: string;
}

export interface ComplianceIssue {
    category: string;
    severity: 'critical' | 'high' | 'medium' | 'low';
    description: string;
    recommendation: string;
}

export interface ComplianceAnalysisResponse {
    document_id: string;
    compliance_score: number;
    overall_status: string;
    issues: ComplianceIssue[];
    category_scores: { [key: string]: number };
    recommendations: string[];
    analysis_date: string;
}

// Legacy interface for backward compatibility
export interface ComplianceInput {
    document_id: string;
    data: {
        [category: string]: {
            [requirement: string]: boolean;
        };
    };
}

export const ComplianceService = {
    // New method matching backend API
    async analyzeCompliance(input: ComplianceAnalysisInput): Promise<ComplianceAnalysisResponse> {
        try {
            const response = await axios.post(`${API_BASE_URL}/compliance`, input, {
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            return response.data;
        } catch (error: any) {
            console.error('Compliance analysis error:', error);
            throw new Error(error.response?.data?.detail || 'Failed to perform compliance analysis');
        }
    },
    
    // Legacy method for backward compatibility
    async checkCompliance(input: ComplianceInput): Promise<ComplianceAnalysisResponse> {
        try {
            // Convert legacy format to new format if needed
            const newInput: ComplianceAnalysisInput = {
                document_id: input.document_id,
                content: JSON.stringify(input.data),
            };
            return await this.analyzeCompliance(newInput);
        } catch (error: any) {
            throw new Error(error.response?.data?.detail || 'Failed to check compliance');
        }
    }
};