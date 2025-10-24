import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  LinearProgress,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Alert,
  Divider,
  useTheme,
  Grid,
} from '@mui/material';
import {
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Lightbulb as RecommendIcon,
} from '@mui/icons-material';
import { RiskAnalysisResponse } from '../services/analysis.service';
import MLInsightsCard from './MLInsightsCard';

interface RiskAnalysisCardProps {
  data: RiskAnalysisResponse;
  loading?: boolean;
}

const RiskAnalysisCard: React.FC<RiskAnalysisCardProps> = ({
  data,
  loading = false,
}) => {
  const theme = useTheme();
  
  // Debug: Log data to console
  React.useEffect(() => {
    console.log('🔍 RiskAnalysisCard - Full data:', data);
    console.log('🔍 RiskAnalysisCard - NLP Insights:', data.nlp_insights);
    console.log('🔍 RiskAnalysisCard - ML Model Used:', data.nlp_insights?.ml_model_used);
  }, [data]);

  const getRiskLevelColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'low':
        return theme.palette.success.main;
      case 'moderate':
      case 'medium':
        return theme.palette.warning.main;
      case 'high':
      case 'critical':
        return theme.palette.error.main;
      default:
        return theme.palette.info.main;
    }
  };

  const getRiskIcon = (level: string) => {
    switch (level.toLowerCase()) {
      case 'low':
        return <CheckCircleIcon />;
      case 'moderate':
      case 'medium':
        return <WarningIcon />;
      case 'high':
      case 'critical':
        return <ErrorIcon />;
      default:
        return <WarningIcon />;
    }
  };

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Risk Analysis
          </Typography>
          <Box sx={{ my: 2 }}>
            <LinearProgress />
          </Box>
        </CardContent>
      </Card>
    );
  }

  return (
    <Grid container spacing={3}>
      {/* Main Risk Analysis Card */}
      <Grid item xs={12} lg={data.nlp_insights ? 6 : 12}>
        <Card elevation={3}>
          <CardContent>
        {/* Header */}
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" fontWeight="bold">
            Risk Analysis
          </Typography>
          <Chip
            icon={getRiskIcon(data.risk_level)}
            label={`${data.risk_level} Risk`}
            sx={{
              bgcolor: getRiskLevelColor(data.risk_level),
              color: '#fff',
              fontWeight: 'bold',
            }}
          />
        </Box>
        {/* Metadata */}
        <Box sx={{ mb: 2 }}>
          <Box display="flex" gap={2} flexWrap="wrap" alignItems="center">
            {data.document_id && (
              <Chip label={`ID: ${data.document_id}`} size="small" variant="outlined" />
            )}
            {data.analysis_date && (
              <Chip
                label={`Analyzed: ${new Date(data.analysis_date).toLocaleString()}`}
                size="small"
                variant="outlined"
              />
            )}
          </Box>
        </Box>

        {/* Risk Score Display */}
        <Box sx={{ mb: 3 }}>
          <Box display="flex" justifyContent="space-between" mb={1}>
            <Typography variant="body2" color="text.secondary">
              Overall Risk Score
            </Typography>
            <Typography variant="h5" fontWeight="bold" color="primary">
              {(data.risk_score * 100).toFixed(1)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={data.risk_score * 100}
            sx={{
              height: 10,
              borderRadius: 5,
              bgcolor: 'rgba(0,0,0,0.1)',
              '& .MuiLinearProgress-bar': {
                borderRadius: 5,
                bgcolor: getRiskLevelColor(data.risk_level),
              },
            }}
          />
          {typeof data.confidence_score === 'number' && (
            <>
              <Box display="flex" justifyContent="space-between" mt={2} mb={1}>
                <Typography variant="body2" color="text.secondary">
                  Confidence
                </Typography>
                <Typography variant="body2" fontWeight="bold" color="text.primary">
                  {(data.confidence_score * 100).toFixed(0)}%
                </Typography>
              </Box>
              <LinearProgress
                variant="determinate"
                value={data.confidence_score * 100}
                sx={{
                  height: 6,
                  borderRadius: 3,
                  bgcolor: 'rgba(0,0,0,0.1)',
                }}
              />
            </>
          )}
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Risk Factors */}
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
            Risk Factors
          </Typography>
          {data.risk_factors.map((factor, index) => (
            <Box key={index} sx={{ mb: 2 }}>
              <Box display="flex" justifyContent="space-between" mb={0.5}>
                <Typography variant="body2" fontWeight="medium">
                  {factor.category}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Score: {(factor.score * 100).toFixed(0)}% (Weight:{' '}
                  {(factor.weight * 100).toFixed(0)}%)
                </Typography>
              </Box>
              <Typography variant="caption" color="text.secondary" display="block" mb={1}>
                {factor.description}
              </Typography>
              <LinearProgress
                variant="determinate"
                value={factor.score * 100}
                sx={{
                  height: 6,
                  borderRadius: 3,
                  bgcolor: 'rgba(0,0,0,0.08)',
                  '& .MuiLinearProgress-bar': {
                    borderRadius: 3,
                    bgcolor:
                      factor.score > 0.7
                        ? theme.palette.error.main
                        : factor.score > 0.4
                        ? theme.palette.warning.main
                        : theme.palette.success.main,
                  },
                }}
              />
              <Box display="flex" justifyContent="flex-end" mt={0.5}>
                {typeof data.factor_confidences?.[factor.category.toLowerCase().replace(/\s+/g, '_')] === 'number' && (
                  <Chip
                    label={`Confidence ${(data.factor_confidences![factor.category.toLowerCase().replace(/\s+/g, '_')] * 100).toFixed(0)}%`}
                    size="small"
                    variant="outlined"
                  />
                )}
              </Box>
            </Box>
          ))}
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Recommendations */}
        {data.recommendations && data.recommendations.length > 0 && (
          <Box>
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Recommendations
            </Typography>
            <List dense>
              {data.recommendations.map((rec, index) => (
                <ListItem key={index} disableGutters>
                  <ListItemIcon sx={{ minWidth: 36 }}>
                    <RecommendIcon color="primary" fontSize="small" />
                  </ListItemIcon>
                  <ListItemText
                    primary={rec}
                    primaryTypographyProps={{ variant: 'body2' }}
                  />
                </ListItem>
              ))}
            </List>
          </Box>
        )}

            {/* Analysis Date */}
            {data.analysis_date && (
              <Box mt={2}>
                <Typography variant="caption" color="text.secondary">
                  Analyzed on: {new Date(data.analysis_date).toLocaleString()}
                </Typography>
              </Box>
            )}
          </CardContent>
        </Card>
      </Grid>

      {/* ML Insights Card */}
      {data.nlp_insights && (
        <Grid item xs={12} lg={6}>
          <MLInsightsCard nlpInsights={data.nlp_insights} />
        </Grid>
      )}
    </Grid>
  );
};

export default RiskAnalysisCard;
