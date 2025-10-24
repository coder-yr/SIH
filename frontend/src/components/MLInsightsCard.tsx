import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  LinearProgress,
  Grid,
  Tooltip,
  Alert,
  Divider,
} from '@mui/material';
import {
  Psychology as AIIcon,
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  TrendingUp,
  TrendingDown,
} from '@mui/icons-material';
import { MLPredictions, NLPInsights } from '../services/analysis.service';

interface MLInsightsCardProps {
  nlpInsights?: NLPInsights;
}

const MLInsightsCard: React.FC<MLInsightsCardProps> = ({ nlpInsights }) => {
  if (!nlpInsights) {
    return null;
  }

  const mlUsed = nlpInsights.ml_model_used;
  const mlPredictions = nlpInsights.ml_predictions;

  const getRiskColor = (value: number): string => {
    if (value >= 0.7) return '#f44336'; // Red
    if (value >= 0.5) return '#ff9800'; // Orange
    if (value >= 0.3) return '#ffc107'; // Yellow
    return '#4caf50'; // Green
  };

  const getRiskLabel = (value: number): string => {
    if (value >= 0.7) return 'High Risk';
    if (value >= 0.5) return 'Moderate Risk';
    if (value >= 0.3) return 'Low-Moderate Risk';
    return 'Low Risk';
  };

  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" alignItems="center" mb={2}>
          <AIIcon sx={{ mr: 1, color: 'primary.main' }} />
          <Typography variant="h6">
            Machine Learning Insights
          </Typography>
          {mlUsed ? (
            <Chip
              icon={<CheckIcon />}
              label="ML Active"
              color="success"
              size="small"
              sx={{ ml: 'auto' }}
            />
          ) : (
            <Chip
              icon={<ErrorIcon />}
              label="ML Unavailable"
              color="warning"
              size="small"
              sx={{ ml: 'auto' }}
            />
          )}
        </Box>

        {mlUsed && mlPredictions ? (
          <>
            {/* ML Probability Scores */}
            <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
              AI Risk Predictions
            </Typography>
            
            <Grid container spacing={2} sx={{ mt: 1 }}>
              {mlPredictions.probs && Object.entries(mlPredictions.probs).map(([key, value]) => (
                <Grid item xs={12} sm={6} key={key}>
                  <Box>
                    <Box display="flex" justifyContent="space-between" mb={0.5}>
                      <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                        {key.replace('_', ' ')}
                      </Typography>
                      <Tooltip title={getRiskLabel(value)}>
                        <Typography variant="body2" fontWeight="bold">
                          {Math.round(value * 100)}%
                        </Typography>
                      </Tooltip>
                    </Box>
                    <LinearProgress
                      variant="determinate"
                      value={value * 100}
                      sx={{
                        height: 8,
                        borderRadius: 4,
                        backgroundColor: 'rgba(0,0,0,0.09)',
                        '& .MuiLinearProgress-bar': {
                          borderRadius: 4,
                          backgroundColor: getRiskColor(value),
                        },
                      }}
                    />
                  </Box>
                </Grid>
              ))}
            </Grid>

            {/* Financial Flags */}
            {nlpInsights.financial_flags && nlpInsights.financial_flags.length > 0 && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" gutterBottom>
                  Financial Flags
                </Typography>
                <Box display="flex" flexWrap="wrap" gap={1}>
                  {nlpInsights.financial_flags.map((f, idx) => (
                    <Chip key={idx} label={f.type} size="small" variant="outlined" />
                  ))}
                </Box>
              </>
            )}

            {/* Mitigation Detection */}
            {mlPredictions.mitigation_prob !== undefined && (
              <>
                <Divider sx={{ my: 2 }} />
                <Box>
                  <Typography variant="subtitle2" gutterBottom>
                    Mitigation Strategy Detection
                  </Typography>
                  <Box display="flex" alignItems="center" mt={1}>
                    {mlPredictions.mitigation_prob >= 0.5 ? (
                      <>
                        <CheckIcon color="success" sx={{ mr: 1 }} />
                        <Typography variant="body2" color="success.main">
                          Mitigation strategies detected ({Math.round(mlPredictions.mitigation_prob * 100)}%)
                        </Typography>
                      </>
                    ) : (
                      <>
                        <ErrorIcon color="warning" sx={{ mr: 1 }} />
                        <Typography variant="body2" color="warning.main">
                          Limited mitigation strategies ({Math.round(mlPredictions.mitigation_prob * 100)}%)
                        </Typography>
                      </>
                    )}
                  </Box>
                </Box>
              </>
            )}

            {/* Overall ML Score */}
            {mlPredictions.overall_score !== undefined && (
              <>
                <Divider sx={{ my: 2 }} />
                <Box>
                  <Typography variant="subtitle2" gutterBottom>
                    ML Overall Risk Score
                  </Typography>
                  <Box display="flex" alignItems="center" mt={1}>
                    {mlPredictions.overall_score >= 0.6 ? (
                      <TrendingUp color="error" sx={{ mr: 1 }} />
                    ) : (
                      <TrendingDown color="success" sx={{ mr: 1 }} />
                    )}
                    <Typography variant="h4" fontWeight="bold" color={getRiskColor(mlPredictions.overall_score)}>
                      {Math.round(mlPredictions.overall_score * 100)}%
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ ml: 1 }}>
                      {getRiskLabel(mlPredictions.overall_score)}
                    </Typography>
                  </Box>
                </Box>
              </>
            )}

            {/* NLP Insights */}
            {nlpInsights.identified_risks && nlpInsights.identified_risks.length > 0 && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" gutterBottom>
                  Identified Risk Categories
                </Typography>
                <Box display="flex" flexWrap="wrap" gap={1} mt={1}>
                  {nlpInsights.identified_risks.map((risk, idx) => (
                    <Chip
                      key={idx}
                      label={risk}
                      size="small"
                      color="warning"
                      variant="outlined"
                    />
                  ))}
                </Box>
              </>
            )}
          </>
        ) : (
          <Alert severity="info" sx={{ mt: 2 }}>
            <Typography variant="body2">
              {nlpInsights.ml_error 
                ? `ML models unavailable: ${nlpInsights.ml_error}`
                : 'Analysis performed using NLP-based methods. ML models not available for this prediction.'}
            </Typography>
          </Alert>
        )}

        {/* Model Info */}
        <Box sx={{ mt: 2, p: 1, bgcolor: 'rgba(0,0,0,0.02)', borderRadius: 1 }}>
          <Typography variant="caption" color="text.secondary">
            {mlUsed 
              ? '✓ Powered by 6 trained ML models for risk prediction'
              : '○ Using NLP-based risk assessment'}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

export default MLInsightsCard;
