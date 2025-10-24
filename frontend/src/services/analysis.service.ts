import axios from 'axios';
import { API_BASE_URL } from '../config';

// ============ Risk Analysis Types ============
export interface RiskAnalysisInput {
  document_id: string;
}

export interface RiskFactor {
  category: string;
  weight: number;
  score: number;
  description: string;
}

export interface MLPredictions {
  probs: {
    financial?: number;
    environmental?: number;
    regulatory?: number;
    schedule?: number;
  };
  mitigation_prob?: number;
  overall_score?: number;
  enhanced_predictions?: any;
}

export interface NLPInsights {
  identified_risks?: string[];
  missing_assessments?: string[];
  has_mitigation?: boolean;
  risk_mentions?: string[];
  keywords?: string[];
  summary?: string;
  sentiment?: {
    positive?: number;
    neutral?: number;
    negative?: number;
    compound?: number;
  };
  topics?: { topic: string; confidence: number }[];
  technical_strengths?: string[];
  technical_weaknesses?: string[];
  financial_strengths?: string[];
  financial_weaknesses?: string[];
  environmental_strengths?: string[];
  environmental_weaknesses?: string[];
  inconsistencies?: { type: string; severity: string; message: string }[];
  financial_flags?: { type: string; details?: any }[];
  ml_predictions?: MLPredictions;
  ml_model_used?: boolean;
  ml_error?: string;
}

export interface RiskAnalysisResponse {
  document_id: string;
  risk_score: number;
  risk_level: string;
  risk_factors: RiskFactor[];
  confidence_score?: number;
  factor_confidences?: { [key: string]: number };
  recommendations: string[];
  analysis_date: string;
  nlp_insights?: NLPInsights;
}

// ============ Compliance Analysis Types ============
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
  audit?: {
    finance_summary?: any;
    pages_with_environment?: number[];
    pages_with_budget?: number[];
  };
}

// ============ Report Generation Types ============
export interface ReportGenerationInput {
  document_id: string;
  report_type?: 'summary' | 'detailed' | 'executive';
}

export interface ReportSection {
  title: string;
  content: string;
  score?: number;
  findings?: string[];
  subsections?: ReportSection[];
}

export interface ReportResponse {
  document_id: string;
  report_type?: string;
  generated_date?: string;
  generated_at?: string;
  analysis_date?: string;
  summary?: string;
  executive_summary?: string;
  overall_score?: number;
  sections: ReportSection[];
  key_findings?: string[];
  recommendations?: string[];
  action_items?: string[];
  next_steps?: string[];
  metadata?: {
    page_count?: number;
    word_count?: number;
    analysis_version?: string;
  };
  nlp_insights?: NLPInsights;
}

// ============ Combined Analysis Types ============
export interface ComprehensiveAnalysis {
  document_id: string;
  risk_analysis: RiskAnalysisResponse;
  compliance_analysis: ComplianceAnalysisResponse;
  report: ReportResponse;
  overall_score: number;
  status: 'completed' | 'partial' | 'failed';
}

// ============ Analysis Service ============
export class AnalysisService {
  private static instance: AnalysisService;
  private baseUrl: string;

  private constructor() {
    this.baseUrl = API_BASE_URL;
  }

  public static getInstance(): AnalysisService {
    if (!AnalysisService.instance) {
      AnalysisService.instance = new AnalysisService();
    }
    return AnalysisService.instance;
  }

  // Risk Analysis
  async analyzeRisk(input: RiskAnalysisInput): Promise<RiskAnalysisResponse> {
    try {
      const response = await axios.get(`${this.baseUrl}/risk/${input.document_id}`);
      return response.data;
    } catch (error: any) {
      console.error('Risk analysis error:', error);
      throw new Error(
        error.response?.data?.detail || 'Failed to perform risk analysis'
      );
    }
  }

  // Compliance Analysis
  async analyzeCompliance(
    input: ComplianceAnalysisInput
  ): Promise<ComplianceAnalysisResponse> {
    try {
      const response = await axios.post(`${this.baseUrl}/compliance`, input, {
        headers: {
          'Content-Type': 'application/json',
        },
      });
      return response.data;
    } catch (error: any) {
      console.error('Compliance analysis error:', error);
      throw new Error(
        error.response?.data?.detail || 'Failed to perform compliance analysis'
      );
    }
  }

  // Report Generation
  async generateReport(input: ReportGenerationInput): Promise<ReportResponse> {
    try {
      const response = await axios.get(`${this.baseUrl}/reports/${input.document_id}`);
      return response.data;
    } catch (error: any) {
      console.error('Report generation error:', error);
      throw new Error(
        error.response?.data?.detail || 'Failed to generate report'
      );
    }
  }

  // Comprehensive Analysis - Runs all analyses
  async performComprehensiveAnalysis(
    documentId: string,
    content: string
  ): Promise<ComprehensiveAnalysis> {
    try {
      const [riskAnalysis, complianceAnalysis, report] = await Promise.allSettled([
        this.analyzeRisk({ document_id: documentId }),
        this.analyzeCompliance({ document_id: documentId, content }),
        this.generateReport({ document_id: documentId }),
      ]);

      const result: ComprehensiveAnalysis = {
        document_id: documentId,
        risk_analysis:
          riskAnalysis.status === 'fulfilled'
            ? riskAnalysis.value
            : ({} as RiskAnalysisResponse),
        compliance_analysis:
          complianceAnalysis.status === 'fulfilled'
            ? complianceAnalysis.value
            : ({} as ComplianceAnalysisResponse),
        report:
          report.status === 'fulfilled' ? report.value : ({} as ReportResponse),
        overall_score: 0,
        status: 'completed',
      };

      // Calculate overall score
      const scores = [];
      if (riskAnalysis.status === 'fulfilled') {
        scores.push((1 - riskAnalysis.value.risk_score) * 100);
      }
      if (complianceAnalysis.status === 'fulfilled') {
        scores.push(complianceAnalysis.value.compliance_score);
      }

      if (scores.length > 0) {
        result.overall_score =
          scores.reduce((a, b) => a + b, 0) / scores.length;
      }

      // Determine status
      const failedCount = [riskAnalysis, complianceAnalysis, report].filter(
        (r) => r.status === 'rejected'
      ).length;

      if (failedCount === 3) {
        result.status = 'failed';
      } else if (failedCount > 0) {
        result.status = 'partial';
      }

      return result;
    } catch (error: any) {
      console.error('Comprehensive analysis error:', error);
      throw new Error(
        error.message || 'Failed to perform comprehensive analysis'
      );
    }
  }

  // Health check for analysis service
  async healthCheck(): Promise<boolean> {
    try {
      const response = await axios.get(`${this.baseUrl.replace('/api/v1', '')}/health`);
      return response.status === 200;
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }
}

// Export singleton instance
export const analysisService = AnalysisService.getInstance();

// Export default for convenience
export default analysisService;
