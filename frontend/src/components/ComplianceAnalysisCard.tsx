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
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  ExpandMore as ExpandMoreIcon,
  Lightbulb as RecommendIcon,
} from '@mui/icons-material';
import { ComplianceAnalysisResponse } from '../services/analysis.service';
import { API_BASE_URL } from '../config';

interface ComplianceAnalysisCardProps {
  data: ComplianceAnalysisResponse;
  loading?: boolean;
}

const ComplianceAnalysisCard: React.FC<ComplianceAnalysisCardProps> = ({
  data,
  loading = false,
}) => {
  const theme = useTheme();

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'compliant':
      case 'passed':
        return theme.palette.success.main;
      case 'partial':
      case 'warning':
        return theme.palette.warning.main;
      case 'non-compliant':
      case 'failed':
        return theme.palette.error.main;
      default:
        return theme.palette.info.main;
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return <ErrorIcon color="error" />;
      case 'high':
        return <WarningIcon color="error" />;
      case 'medium':
        return <WarningIcon color="warning" />;
      case 'low':
        return <InfoIcon color="info" />;
      default:
        return <InfoIcon />;
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return theme.palette.error.dark;
      case 'high':
        return theme.palette.error.main;
      case 'medium':
        return theme.palette.warning.main;
      case 'low':
        return theme.palette.info.main;
      default:
        return theme.palette.grey[500];
    }
  };

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Compliance Analysis
          </Typography>
          <Box sx={{ my: 2 }}>
            <LinearProgress />
          </Box>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card elevation={3}>
      <CardContent>
        {/* Header */}
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" fontWeight="bold">
            Compliance Analysis
          </Typography>
          <Chip
            icon={
              data.overall_status.toLowerCase() === 'compliant' ? (
                <CheckCircleIcon />
              ) : (
                <WarningIcon />
              )
            }
            label={data.overall_status}
            sx={{
              bgcolor: getStatusColor(data.overall_status),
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

        {/* Compliance Score */}
        <Box sx={{ mb: 3 }}>
          <Box display="flex" justifyContent="space-between" mb={1}>
            <Typography variant="body2" color="text.secondary">
              Overall Compliance Score
            </Typography>
            <Typography variant="h5" fontWeight="bold" color="primary">
              {data.compliance_score.toFixed(1)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={data.compliance_score}
            sx={{
              height: 10,
              borderRadius: 5,
              bgcolor: 'rgba(0,0,0,0.1)',
              '& .MuiLinearProgress-bar': {
                borderRadius: 5,
                bgcolor:
                  data.compliance_score >= 80
                    ? theme.palette.success.main
                    : data.compliance_score >= 60
                    ? theme.palette.warning.main
                    : theme.palette.error.main,
              },
            }}
          />
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Category Scores */}
        {data.category_scores && Object.keys(data.category_scores).length > 0 && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Category Scores
            </Typography>
            {Object.entries(data.category_scores).map(([category, score]) => (
              <Box key={category} sx={{ mb: 2 }}>
                <Box display="flex" justifyContent="space-between" mb={0.5}>
                  <Typography variant="body2" fontWeight="medium">
                    {category.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {score.toFixed(1)}%
                  </Typography>
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={score}
                  sx={{
                    height: 6,
                    borderRadius: 3,
                    bgcolor: 'rgba(0,0,0,0.08)',
                    '& .MuiLinearProgress-bar': {
                      borderRadius: 3,
                      bgcolor:
                        score >= 80
                          ? theme.palette.success.main
                          : score >= 60
                          ? theme.palette.warning.main
                          : theme.palette.error.main,
                    },
                  }}
                />
              </Box>
            ))}
          </Box>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Issues */}
        {data.issues && data.issues.length > 0 && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Compliance Issues ({data.issues.length})
            </Typography>
            {data.issues.map((issue, index) => (
              <Accordion key={index} sx={{ mb: 1 }}>
                <AccordionSummary
                  expandIcon={<ExpandMoreIcon />}
                  sx={{
                    bgcolor: `${getSeverityColor(issue.severity)}15`,
                    '&:hover': {
                      bgcolor: `${getSeverityColor(issue.severity)}25`,
                    },
                  }}
                >
                  <Box display="flex" alignItems="center" width="100%">
                    <Box mr={1}>{getSeverityIcon(issue.severity)}</Box>
                    <Box flex={1}>
                      <Typography variant="body2" fontWeight="medium">
                        {issue.category}
                      </Typography>
                    </Box>
                    <Chip
                      label={issue.severity}
                      size="small"
                      sx={{
                        bgcolor: getSeverityColor(issue.severity),
                        color: '#fff',
                        fontSize: '0.7rem',
                      }}
                    />
                  </Box>
                </AccordionSummary>
                <AccordionDetails>
                  <Box>
                    <Typography variant="body2" color="text.secondary" paragraph>
                      <strong>Description:</strong> {issue.description}
                    </Typography>
                    <Alert severity="info" icon={<RecommendIcon />}>
                      <Typography variant="body2">
                        <strong>Recommendation:</strong> {issue.recommendation}
                      </Typography>
                    </Alert>
                  </Box>
                </AccordionDetails>
              </Accordion>
            ))}
          </Box>
        )}

        {data.issues && data.issues.length === 0 && (
          <Alert severity="success" sx={{ mb: 3 }}>
            No compliance issues found. Document meets all compliance requirements.
          </Alert>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Recommendations */}
        {data.recommendations && data.recommendations.length > 0 && (
          <Box>
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              General Recommendations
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

        {/* Audit summary and exports */}
        {data.audit && (
          <Box sx={{ mt: 3 }}>
            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Audit Summary
            </Typography>
            {data.audit.finance_summary && (
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 1 }}>
                <Chip
                  label={`BOQ Found: ${data.audit.finance_summary.boq_found ? 'Yes' : 'No'}`}
                  size="small"
                  color={data.audit.finance_summary.boq_found ? 'success' : 'warning'}
                  variant="outlined"
                />
                {typeof data.audit.finance_summary.unit_rate_coverage === 'number' && (
                  <Chip
                    label={`Unit-rate Coverage: ${Math.round((data.audit.finance_summary.unit_rate_coverage || 0) * 100)}%`}
                    size="small"
                    variant="outlined"
                  />
                )}
                {typeof data.audit.finance_summary.budget_total === 'number' && (
                  <Chip
                    label={`Budget Total: ${Math.round(data.audit.finance_summary.budget_total)}`}
                    size="small"
                    variant="outlined"
                  />
                )}
              </Box>
            )}
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mb: 2 }}>
              {data.audit.pages_with_budget && data.audit.pages_with_budget.length > 0 && (
                <Chip label={`Budget pages: ${data.audit.pages_with_budget.join(', ')}`} size="small" />
              )}
              {data.audit.pages_with_environment && data.audit.pages_with_environment.length > 0 && (
                <Chip label={`Env pages: ${data.audit.pages_with_environment.join(', ')}`} size="small" />
              )}
            </Box>
            {data.document_id && (
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <Chip
                  component="a"
                  href={`${API_BASE_URL}/compliance/audit/${data.document_id}?format=json`}
                  clickable
                  label="Download JSON"
                  color="primary"
                  variant="outlined"
                  size="small"
                  target="_blank"
                  rel="noopener noreferrer"
                />
                <Chip
                  component="a"
                  href={`${API_BASE_URL}/compliance/audit/${data.document_id}?format=csv`}
                  clickable
                  label="Download CSV"
                  color="primary"
                  variant="outlined"
                  size="small"
                  target="_blank"
                  rel="noopener noreferrer"
                />
                <Chip
                  component="a"
                  href={`${API_BASE_URL}/compliance/audit/${data.document_id}?format=pdf`}
                  clickable
                  label="Open PDF"
                  color="secondary"
                  variant="outlined"
                  size="small"
                  target="_blank"
                  rel="noopener noreferrer"
                />
              </Box>
            )}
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
  );

};

export default ComplianceAnalysisCard;
