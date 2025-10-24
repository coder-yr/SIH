import React, { useEffect, useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  CircularProgress,
  Alert,
  Grid,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Button,
  Paper,
} from '@mui/material';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Warning as WarningIcon,
  CheckCircle as CheckIcon,
  TrendingUp,
  Lightbulb as RecommendIcon,
  ArrowBack,
} from '@mui/icons-material';
import { analysisService, RiskAnalysisResponse } from '../services/analysis.service';
import MLInsightsCard from '../components/MLInsightsCard';

const RiskAnalysisPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [riskData, setRiskData] = useState<RiskAnalysisResponse | null>(null);

  useEffect(() => {
    if (!id) {
      setError('No document ID provided');
      setLoading(false);
      return;
    }

    const fetchRiskAnalysis = async () => {
      try {
        setLoading(true);
        const data = await analysisService.analyzeRisk({ document_id: id });
        setRiskData(data);
        setError(null);
      } catch (err: any) {
        console.error('Risk analysis error:', err);
        setError(err.message || 'Failed to fetch risk analysis');
      } finally {
        setLoading(false);
      }
    };

    fetchRiskAnalysis();
  }, [id]);

  const getRiskColor = (level: string): string => {
    const lowerLevel = level.toLowerCase();
    if (lowerLevel.includes('critical')) return 'error';
    if (lowerLevel.includes('high')) return 'error';
    if (lowerLevel.includes('moderate')) return 'warning';
    return 'success';
  };

  const getRiskIcon = (score: number) => {
    if (score >= 0.7) return <WarningIcon color="error" />;
    if (score >= 0.5) return <WarningIcon color="warning" />;
    return <CheckIcon color="success" />;
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
        <Button startIcon={<ArrowBack />} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  if (!riskData) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="info">No risk analysis data available</Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box display="flex" alignItems="center" mb={3}>
        <Button startIcon={<ArrowBack />} onClick={() => navigate(-1)} sx={{ mr: 2 }}>
          Back
        </Button>
        <Typography variant="h4" component="h1">
          Risk Analysis Report
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* Risk Overview Card */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Risk Assessment Overview
              </Typography>
              
              <Box display="flex" alignItems="center" my={3}>
                {getRiskIcon(riskData.risk_score)}
                <Box ml={2}>
                  <Typography variant="h3" fontWeight="bold">
                    {Math.round(riskData.risk_score * 100)}%
                  </Typography>
                  <Chip
                    label={riskData.risk_level}
                    color={getRiskColor(riskData.risk_level) as any}
                    sx={{ mt: 1 }}
                  />
                </Box>
              </Box>

              <Divider sx={{ my: 2 }} />

              <Typography variant="subtitle2" gutterBottom>
                Risk Factors
              </Typography>
              <List dense>
                {riskData.risk_factors.map((factor, idx) => (
                  <ListItem key={idx}>
                    <ListItemIcon sx={{ minWidth: 40 }}>
                      {getRiskIcon(factor.score)}
                    </ListItemIcon>
                    <ListItemText
                      primary={factor.category}
                      secondary={`${Math.round(factor.score * 100)}% - ${factor.description}`}
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* ML Insights Card */}
        <Grid item xs={12} md={6}>
          <MLInsightsCard nlpInsights={riskData.nlp_insights} />
        </Grid>

        {/* Recommendations Card */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom display="flex" alignItems="center">
                <RecommendIcon sx={{ mr: 1 }} />
                Recommendations
              </Typography>
              <List>
                {riskData.recommendations.map((rec, idx) => (
                  <ListItem key={idx}>
                    <ListItemIcon sx={{ minWidth: 40 }}>
                      <TrendingUp color="primary" />
                    </ListItemIcon>
                    <ListItemText primary={rec} />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Analysis Metadata */}
        <Grid item xs={12}>
          <Paper sx={{ p: 2, bgcolor: 'rgba(0,0,0,0.02)' }}>
            <Typography variant="caption" color="text.secondary">
              Document ID: {riskData.document_id} | 
              Analysis Date: {new Date(riskData.analysis_date).toLocaleString()} |
              {riskData.nlp_insights?.ml_model_used ? ' ML Models: Active ✓' : ' ML Models: Unavailable'}
            </Typography>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default RiskAnalysisPage;
