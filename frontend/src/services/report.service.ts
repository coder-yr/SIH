import axios from 'axios';
import { API_BASE_URL } from '../config';

// Updated to match backend API structure
export interface ReportGenerationInput {
    document_id: string;
    content: string;
    report_type?: 'summary' | 'detailed' | 'executive';
}

export interface ReportSection {
    title: string;
    content: string;
    subsections?: ReportSection[];
}

export interface ReportResponse {
    document_id: string;
    report_type: string;
    generated_date: string;
    summary: string;
    sections: ReportSection[];
    key_findings: string[];
    recommendations: string[];
    metadata: {
        page_count: number;
        word_count: number;
        analysis_version: string;
    };
}

// Legacy interfaces for backward compatibility
export interface ReportInput {
    document_id: string;
    data: {
        risk: {
            score: number;
            factors: string[];
        };
        compliance: {
            score: number;
            issues: string[];
        };
        technical: {
            score: number;
            comments: string[];
        };
    };
}

export interface Section {
    title: string;
    content: string;
    score: number;
    findings: string[];
}

export interface LegacyReportResponse {
    document_id: string;
    generated_at: string;
    executive_summary: string;
    sections: Section[];
    overall_score: number;
    recommendations: string[];
    action_items: string[];
    next_steps: string[];
}

export const ReportService = {
    // New method matching backend API
    async generateReport(input: ReportGenerationInput): Promise<ReportResponse> {
        try {
            const response = await axios.post(`${API_BASE_URL}/reports`, input, {
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            return response.data;
        } catch (error: any) {
            console.error('Report generation error:', error);
            throw new Error(error.response?.data?.detail || 'Failed to generate report');
        }
    },
    
    // Export printable HTML report
    async exportReportHtml(input: ReportGenerationInput): Promise<string> {
        try {
            const response = await axios.post(`${API_BASE_URL}/reports/export`, input, {
                headers: { 'Content-Type': 'application/json' },
                responseType: 'text',
            });
            return response.data as string;
        } catch (error: any) {
            console.error('Report export error:', error);
            throw new Error(error.response?.data?.detail || 'Failed to export report');
        }
    },
    
    // Legacy method for backward compatibility
    async generateLegacyReport(input: ReportInput): Promise<ReportResponse> {
        try {
            // Convert legacy format to new format
            const newInput: ReportGenerationInput = {
                document_id: input.document_id,
                content: JSON.stringify(input.data),
                report_type: 'detailed',
            };
            return await this.generateReport(newInput);
        } catch (error: any) {
            throw new Error(error.response?.data?.detail || 'Failed to generate report');
        }
    }
};