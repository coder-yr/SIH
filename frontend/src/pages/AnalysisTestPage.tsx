import React, { useState } from 'react';
import {
  Container,
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  Alert,
  CircularProgress,
  Grid,
} from '@mui/material';
import { analysisService } from '../services/analysis.service';
import RiskAnalysisCard from '../components/RiskAnalysisCard';
import ComplianceAnalysisCard from '../components/ComplianceAnalysisCard';
import ReportCard from '../components/ReportCard';

/**
 * Test page for demonstrating analysis integration
 * This is a development/testing component
 */
const AnalysisTestPage: React.FC = () => {
  const [documentId, setDocumentId] = useState('test-doc-001');
  const [content, setContent] = useState(
    'This is a sample DPR document for road construction project in Assam. ' +
    'The project involves construction of 50km highway connecting two districts. ' +
    'Estimated cost is Rs. 100 crores. Environmental clearance is pending. ' +
    'Technical feasibility study has been completed.'
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  const handleAnalyze = async () => {
    if (!documentId || !content) {
      setError('Please provide both document ID and content');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const analysisResult = await analysisService.performComprehensiveAnalysis(
        documentId,
        content
      );
      setResult(analysisResult);
    } catch (err: any) {
      setError(err.message || 'Analysis failed');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRiskOnly = async () => {
    if (!documentId || !content) {
      setError('Please provide both document ID and content');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const riskResult = await analysisService.analyzeRisk({
        document_id: documentId,
        content: content,
      });
      setResult({
        document_id: documentId,
        risk_analysis: riskResult,
        compliance_analysis: {},
        report: {},
        overall_score: (1 - riskResult.risk_score) * 100,
        status: 'completed',
      });
    } catch (err: any) {
      setError(err.message || 'Risk analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleComplianceOnly = async () => {
    if (!documentId || !content) {
      setError('Please provide both document ID and content');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const complianceResult = await analysisService.analyzeCompliance({
        document_id: documentId,
        content: content,
      });
      setResult({
        document_id: documentId,
        risk_analysis: {},
        compliance_analysis: complianceResult,
        report: {},
        overall_score: complianceResult.compliance_score,
        status: 'completed',
      });
    } catch (err: any) {
      setError(err.message || 'Compliance analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleReportOnly = async () => {
    if (!documentId || !content) {
      setError('Please provide both document ID and content');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const reportResult = await analysisService.generateReport({
        document_id: documentId,
        content: content,
        report_type: 'detailed',
      });
      setResult({
        document_id: documentId,
        risk_analysis: {},
        compliance_analysis: {},
        report: reportResult,
        overall_score: 85,
        status: 'completed',
      });
    } catch (err: any) {
      setError(err.message || 'Report generation failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Analysis Integration Test Page
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        This page is for testing the analysis service integration. Enter a document
        ID and content to test the analysis endpoints.
      </Typography>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Document ID"
              value={documentId}
              onChange={(e) => setDocumentId(e.target.value)}
              disabled={loading}
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              multiline
              rows={6}
              label="Document Content"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              disabled={loading}
              placeholder="Enter document content here..."
            />
          </Grid>
          <Grid item xs={12}>
            <Box display="flex" gap={2} flexWrap="wrap">
              <Button
                variant="contained"
                onClick={handleAnalyze}
                disabled={loading}
              >
                Run All Analyses
              </Button>
              <Button
                variant="outlined"
                onClick={handleRiskOnly}
                disabled={loading}
              >
                Risk Only
              </Button>
              <Button
                variant="outlined"
                onClick={handleComplianceOnly}
                disabled={loading}
              >
                Compliance Only
              </Button>
              <Button
                variant="outlined"
                onClick={handleReportOnly}
                disabled={loading}
              >
                Report Only
              </Button>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {loading && (
        <Box display="flex" justifyContent="center" my={4}>
          <CircularProgress />
        </Box>
      )}

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {result && !loading && (
        <Box>
          <Paper sx={{ p: 3, mb: 3, bgcolor: 'primary.main', color: 'white' }}>
            <Typography variant="h6">Overall Score</Typography>
            <Typography variant="h3" fontWeight="bold">
              {result.overall_score.toFixed(1)}%
            </Typography>
            <Typography variant="body2">Status: {result.status}</Typography>
          </Paper>

          <Grid container spacing={3}>
            {result.risk_analysis?.document_id && (
              <Grid item xs={12} lg={6}>
                <RiskAnalysisCard data={result.risk_analysis} />
              </Grid>
            )}
            {result.compliance_analysis?.document_id && (
              <Grid item xs={12} lg={6}>
                <ComplianceAnalysisCard data={result.compliance_analysis} />
              </Grid>
            )}
            {result.report?.document_id && (
              <Grid item xs={12}>
                <ReportCard data={result.report} />
              </Grid>
            )}
          </Grid>

          {result.status === 'partial' && (
            <Alert severity="warning" sx={{ mt: 3 }}>
              Some analysis components failed. Showing available results only.
            </Alert>
          )}
        </Box>
      )}
    </Container>
  );
};

export default AnalysisTestPage;
