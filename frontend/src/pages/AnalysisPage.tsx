import React, { useEffect, useState } from 'react';
import {
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  Grid,
  Paper,
  Tabs,
  Tab,
  Container,
  Breadcrumbs,
  Link,
  Chip,
} from '@mui/material';
import { useTranslation } from 'react-i18next';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Assessment as AssessmentIcon,
  Security as SecurityIcon,
  Description as DescriptionIcon,
  Refresh as RefreshIcon,
  ArrowBack as ArrowBackIcon,
  Home as HomeIcon,
} from '@mui/icons-material';
import { API_BASE_URL } from '../config';

// Import analysis service and components
import {
  analysisService,
  ComprehensiveAnalysis,
} from '../services/analysis.service';
import RiskAnalysisCard from '../components/RiskAnalysisCard';
import ComplianceAnalysisCard from '../components/ComplianceAnalysisCard';
import FinanceAnalysisCard from '../components/FinanceAnalysisCard';
import ReportCard from '../components/ReportCard';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

// Minimal shape for extracted tables from backend
interface ExtractedTable {
  page?: number;
  columns?: string[];
  rows?: string[][];
  table_index?: number;
  extraction_engine?: string;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`analysis-tabpanel-${index}`}
      aria-labelledby={`analysis-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  );
}

const AnalysisPage: React.FC = () => {
  const { t } = useTranslation();
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [analysisData, setAnalysisData] = useState<ComprehensiveAnalysis | null>(
    null
  );
  const [currentTab, setCurrentTab] = useState(0);
  const [documentContent, setDocumentContent] = useState<string>('');
  const [extractedTables, setExtractedTables] = useState<ExtractedTable[]>([]);

  // Fetch document content (you would typically get this from your document service)
  const fetchDocumentContent = async (documentId: string) => {
    try {
      const token = localStorage.getItem('token');
      if (!token) {
        throw new Error('No authentication token found. Please login.');
      }

      // Use the correct endpoint with authentication
      const response = await fetch(`${API_BASE_URL}/dpr/documents/${documentId}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (!response.ok) {
        if (response.status === 401) {
          throw new Error('Authentication failed. Please login again.');
        }
        if (response.status === 404) {
          throw new Error('Document not found.');
        }
        throw new Error('Failed to fetch document');
      }
      
      const data = await response.json();

      // Extract content from the document
      // The document might have extracted_info with text content
      const document = data.document;
      if (!document) {
        throw new Error('No document data received');
      }
      
      // Capture extracted tables for BOQ/Budget visualization
      const tables: ExtractedTable[] = document.extracted_info?.tables || [];
      if (Array.isArray(tables)) {
        setExtractedTables(tables);
      } else {
        setExtractedTables([]);
      }

      // Try to get content from various possible fields
      const content = document.content || 
                     document.text || 
                     document.extracted_info?.text_preview ||
                     document.extracted_info?.text ||
                     document.description ||
                     '';
      
      if (!content) {
        // If no content, create a summary from metadata
        return `Document: ${document.title || document.file_name || 'Untitled'}
Project Type: ${document.project_type || 'Not specified'}
State: ${document.state || 'Not specified'}
District: ${document.district || 'Not specified'}
Estimated Cost: ${document.estimated_cost ? '₹' + document.estimated_cost.toLocaleString() : 'Not specified'}
Duration: ${document.project_duration || 'Not specified'} months
Description: ${document.description || 'No description provided'}

Status: Document uploaded successfully. Full content extraction may require processing.`;
      }
      
      return content;
    } catch (err: any) {
      console.error('Error fetching document:', err);
      throw new Error(err.message || 'Failed to fetch document content');
    }
  };

  // Perform comprehensive analysis
  const performAnalysis = async () => {
    if (!id) {
      setError('No document ID provided');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // First, fetch document content
      let content = documentContent;
      if (!content) {
        content = await fetchDocumentContent(id);
        setDocumentContent(content);
      }

      // Perform comprehensive analysis
      const result = await analysisService.performComprehensiveAnalysis(
        id,
        content
      );

      setAnalysisData(result);

      // Check if analysis was partial or failed
      if (result.status === 'failed') {
        setError('Analysis failed. Please try again.');
      } else if (result.status === 'partial') {
        setError(
          'Some analysis components failed. Showing available results.'
        );
      }
    } catch (err: any) {
      console.error('Analysis error:', err);
      setError(err.message || 'Failed to perform analysis');
    } finally {
      setLoading(false);
    }
  };

  // Load analysis on mount
  useEffect(() => {
    if (id) {
      performAnalysis();
    }
  }, [id]);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setCurrentTab(newValue);
  };

  const handleRefresh = () => {
    performAnalysis();
  };

  const handleDownloadReport = () => {
    if (!analysisData?.report) return;
    
    // Create a downloadable report
    const reportContent = JSON.stringify(analysisData.report, null, 2);
    const blob = new Blob([reportContent], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `analysis-report-${id}-${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const handlePrintReport = () => {
    window.print();
  };

  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      {/* Breadcrumbs */}
      <Breadcrumbs sx={{ mb: 2 }}>
        <Link
          color="inherit"
          href="#"
          onClick={(e) => {
            e.preventDefault();
            navigate('/dashboard');
          }}
          sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}
        >
          <HomeIcon fontSize="small" />
          Dashboard
        </Link>
        <Typography color="text.primary">Analysis</Typography>
      </Breadcrumbs>

      {/* Header */}
      <Box
        display="flex"
        justifyContent="space-between"
        alignItems="center"
        mb={3}
        flexWrap="wrap"
        gap={2}
      >
        <Box>
          <Typography variant="h4" component="h1" fontWeight="bold" gutterBottom>
            {t('analysis.title') || 'Document Analysis'}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Document ID: {id}
          </Typography>
        </Box>
        <Box display="flex" gap={2}>
          <Button
            variant="outlined"
            startIcon={<ArrowBackIcon />}
            onClick={() => navigate(-1)}
          >
            {t('common.back') || 'Back'}
          </Button>
          <Button
            variant="contained"
            startIcon={<RefreshIcon />}
            onClick={handleRefresh}
            disabled={loading}
          >
            {t('common.refresh') || 'Refresh'}
          </Button>
        </Box>
      </Box>

      {/* Overall Score Card */}
      {analysisData && !loading && (
        <Paper elevation={2} sx={{ p: 3, mb: 3, bgcolor: 'primary.main', color: 'white' }}>
          <Grid container spacing={3} alignItems="center">
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Overall Analysis Score
              </Typography>
              <Typography variant="h2" fontWeight="bold">
                {analysisData.overall_score.toFixed(1)}%
              </Typography>
              <Chip
                label={analysisData.status.toUpperCase()}
                sx={{
                  mt: 1,
                  bgcolor: 'white',
                  color: 'primary.main',
                  fontWeight: 'bold',
                }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <Grid container spacing={2}>
                <Grid item xs={4}>
                  <Typography variant="body2" gutterBottom>
                    Risk Level
                  </Typography>
                  <Typography variant="h6" fontWeight="bold">
                    {analysisData.risk_analysis?.risk_level || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="body2" gutterBottom>
                    Compliance
                  </Typography>
                  <Typography variant="h6" fontWeight="bold">
                    {analysisData.compliance_analysis?.overall_status || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="body2" gutterBottom>
                    Report Type
                  </Typography>
                  <Typography variant="h6" fontWeight="bold">
                    {analysisData.report?.report_type || 'N/A'}
                  </Typography>
                </Grid>
              </Grid>
            </Grid>
          </Grid>
        </Paper>
      )}

      {/* Loading State */}
      {loading && (
        <Box display="flex" flexDirection="column" alignItems="center" py={8}>
          <CircularProgress size={60} sx={{ mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            {t('analysis.analyzing') || 'Analyzing document...'}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            This may take a few moments
          </Typography>
        </Box>
      )}

      {/* Error State */}
      {error && (
        <Alert
          severity="error"
          sx={{ mb: 3 }}
          action={
            <Button color="inherit" size="small" onClick={handleRefresh}>
              {t('common.retry') || 'Retry'}
            </Button>
          }
        >
          {error}
        </Alert>
      )}

      {/* Analysis Results Tabs */}
      {!loading && analysisData && (
        <Paper elevation={1}>
          <Tabs
            value={currentTab}
            onChange={handleTabChange}
            aria-label="analysis tabs"
            variant="fullWidth"
            sx={{
              borderBottom: 1,
              borderColor: 'divider',
            }}
          >
            <Tab
              icon={<AssessmentIcon />}
              label={t('analysis.tabs.risk') || 'Risk Analysis'}
              id="analysis-tab-0"
              aria-controls="analysis-tabpanel-0"
            />
            <Tab
              icon={<SecurityIcon />}
              label={t('analysis.tabs.compliance') || 'Compliance'}
              id="analysis-tab-1"
              aria-controls="analysis-tabpanel-1"
            />
            <Tab
              icon={<DescriptionIcon />}
              label={t('analysis.tabs.report') || 'Report'}
              id="analysis-tab-2"
              aria-controls="analysis-tabpanel-2"
            />
          </Tabs>

          {/* Risk Analysis Tab */}
          <TabPanel value={currentTab} index={0}>
            {analysisData.risk_analysis && analysisData.risk_analysis.document_id ? (
              <RiskAnalysisCard data={analysisData.risk_analysis} />
            ) : (
              <Alert severity="warning">
                Risk analysis data is not available
              </Alert>
            )}
          </TabPanel>

          {/* Compliance Analysis Tab */}
          <TabPanel value={currentTab} index={1}>
            {analysisData.compliance_analysis && analysisData.compliance_analysis.document_id ? (
              <Box display="grid" gap={2}>
                <ComplianceAnalysisCard data={analysisData.compliance_analysis} />
                {extractedTables.length > 0 && (
                  <FinanceAnalysisCard
                    tables={extractedTables}
                    auditFinanceSummary={analysisData.compliance_analysis?.audit?.finance_summary as any}
                  />
                )}
              </Box>
            ) : (
              <Alert severity="warning">Compliance analysis data is not available</Alert>
            )}
          </TabPanel>

          {/* Report Tab */}
          <TabPanel value={currentTab} index={2}>
            {analysisData.report && analysisData.report.document_id ? (
              <ReportCard
                data={analysisData.report}
                onDownload={handleDownloadReport}
                onPrint={handlePrintReport}
              />
            ) : (
              <Alert severity="warning">Report data is not available</Alert>
            )}
          </TabPanel>
        </Paper>
      )}

      {/* No Data State */}
      {!loading && !error && !analysisData && (
        <Paper sx={{ p: 8, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary" gutterBottom>
            {t('analysis.noData') || 'No analysis data available'}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
            Click the button below to start analysis
          </Typography>
          <Button
            variant="contained"
            size="large"
            startIcon={<AssessmentIcon />}
            onClick={performAnalysis}
          >
            {t('analysis.startAnalysis') || 'Start Analysis'}
          </Button>
        </Paper>
      )}
    </Container>
  );
};

export default AnalysisPage;
