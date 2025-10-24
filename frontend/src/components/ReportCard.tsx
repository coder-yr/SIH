import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Button,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  useTheme,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Description as DescriptionIcon,
  ExpandMore as ExpandMoreIcon,
  KeyboardArrowRight as ArrowRightIcon,
  Download as DownloadIcon,
  Print as PrintIcon,
  Lightbulb as RecommendIcon,
  Star as KeyFindingIcon,
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  WarningAmber as WarningIcon,
} from '@mui/icons-material';
import { ReportResponse } from '../services/analysis.service';
import { ReportService, ReportGenerationInput } from '../services/report.service';

interface ReportCardProps {
  data: ReportResponse;
  loading?: boolean;
  onDownload?: (html?: string) => void;
  onPrint?: () => void;
  // minimal info to re-export if needed
  exportInput?: Partial<ReportGenerationInput> & { document_id?: string };
}

const ReportCard: React.FC<ReportCardProps> = ({
  data,
  loading = false,
  onDownload,
  onPrint,
  exportInput,
}) => {
  const theme = useTheme();
  const [expandedSection, setExpandedSection] = useState<string | false>(false);

  const handleSectionChange =
    (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
      setExpandedSection(isExpanded ? panel : false);
    };

  const reportType = data.report_type ?? 'Summary';
  const summaryText =
    data.summary ?? data.executive_summary ?? 'Summary not available.\nPlease review the detailed sections below.';
  const keyFindings =
    (data.key_findings && data.key_findings.length > 0
      ? data.key_findings
      : data.action_items) ?? [];
  const recommendations =
    (data.recommendations && data.recommendations.length > 0
      ? data.recommendations
      : data.next_steps) ?? [];
  const generatedDate = data.generated_date ?? data.generated_at ?? data.analysis_date;
  const metadata = data.metadata;
  const documentId = data.document_id;

  const getReportTypeColor = (type?: string) => {
    const normalized = (type ?? 'summary').toLowerCase();
    switch (normalized) {
      case 'executive':
        return theme.palette.primary.main;
      case 'detailed':
        return theme.palette.info.main;
      case 'summary':
        return theme.palette.success.main;
      default:
        return theme.palette.grey[500];
    }
  };

  const renderSection = (section: any, level: number = 0) => {
    const sectionTitle = section.title ?? 'Section';
    const sectionContent = section.content ?? 'Content not available.';
    return (
      <Box key={`${sectionTitle}-${level}`} sx={{ ml: level * 2 }}>
        <Typography
          variant={level === 0 ? 'h6' : 'subtitle1'}
          fontWeight="bold"
          gutterBottom
          sx={{ mt: level > 0 ? 2 : 0 }}
        >
          {sectionTitle}
        </Typography>
        <Typography
          variant="body2"
          color="text.secondary"
          paragraph
          sx={{ whiteSpace: 'pre-line' }}
        >
          {sectionContent}
        </Typography>
        {section.subsections &&
          section.subsections.map((subsection: any) =>
            renderSection(subsection, level + 1)
          )}
      </Box>
    );
  };

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Analysis Report
          </Typography>
          <Box sx={{ my: 2 }}>
            <Typography variant="body2" color="text.secondary">
              Generating report...
            </Typography>
          </Box>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card elevation={3}>
      <CardContent>
        {/* Header with Actions */}
        <Box
          display="flex"
          justifyContent="space-between"
          alignItems="center"
          mb={2}
          flexWrap="wrap"
        >
          <Box display="flex" alignItems="center" gap={1}>
            <DescriptionIcon color="primary" />
            <Typography variant="h6" fontWeight="bold">
              Analysis Report
            </Typography>
            <Chip
              label={reportType}
              size="small"
              sx={{
                bgcolor: getReportTypeColor(reportType),
                color: '#fff',
                fontWeight: 'bold',
                ml: 1,
              }}
            />
          </Box>
          <Box>
            {onDownload && (
              <Tooltip title="Download / Print as PDF">
                <IconButton
                  onClick={async () => {
                    try {
                      const payload: ReportGenerationInput = {
                        document_id: exportInput?.document_id || documentId,
                        content: (exportInput as any)?.content || data.summary || '',
                        report_type: (exportInput as any)?.report_type || (data.report_type as any) || 'detailed',
                      } as ReportGenerationInput;
                      const html = await ReportService.exportReportHtml(payload);
                      const blob = new Blob([html], { type: 'text/html' });
                      const url = URL.createObjectURL(blob);
                      window.open(url, '_blank');
                      onDownload?.(html);
                    } catch (e) {
                      console.error('Failed to export report:', e);
                    }
                  }}
                  size="small"
                  color="primary"
                >
                  <DownloadIcon />
                </IconButton>
              </Tooltip>
            )}
            {onPrint && (
              <Tooltip title="Print Report">
                <IconButton onClick={onPrint} size="small" color="primary">
                  <PrintIcon />
                </IconButton>
              </Tooltip>
            )}
          </Box>
        </Box>

        {/* Metadata */}
        <Box sx={{ mb: 2 }}>
          <Box display="flex" gap={2} flexWrap="wrap" alignItems="center">
            {documentId && (
              <Chip label={`ID: ${documentId}`} size="small" variant="outlined" />
            )}
            {generatedDate && (
              <Chip
                label={`Generated: ${new Date(generatedDate).toLocaleString()}`}
                size="small"
                variant="outlined"
              />
            )}
          </Box>
        </Box>

        {metadata && (
          <Box sx={{ mb: 2 }}>
            <Box display="flex" gap={2} flexWrap="wrap">
              {metadata.page_count !== undefined && (
                <Chip
                  label={`${metadata.page_count} pages`}
                  size="small"
                  variant="outlined"
                />
              )}
              {metadata.word_count !== undefined && (
                <Chip
                  label={`${metadata.word_count.toLocaleString()} words`}
                  size="small"
                  variant="outlined"
                />
              )}
              {metadata.analysis_version && (
                <Chip
                  label={`v${metadata.analysis_version}`}
                  size="small"
                  variant="outlined"
                />
              )}
            </Box>
          </Box>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Executive Summary */}
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" fontWeight="bold" gutterBottom>
            Executive Summary
          </Typography>
          <Typography
            variant="body2"
            color="text.secondary"
            paragraph
            sx={{ whiteSpace: 'pre-line' }}
          >
            {summaryText}
          </Typography>
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Key Findings */}
        {keyFindings.length > 0 && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Key Findings
            </Typography>
            <List dense>
                {keyFindings.map((finding, index) => (
                <ListItem key={index} disableGutters>
                  <ListItemIcon sx={{ minWidth: 36 }}>
                    <KeyFindingIcon color="primary" fontSize="small" />
                  </ListItemIcon>
                  <ListItemText
                    primary={finding}
                    primaryTypographyProps={{ variant: 'body2' }}
                  />
                </ListItem>
              ))}
            </List>
          </Box>
        )}

        {data.nlp_insights && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              AI Insights
            </Typography>
            {(data.nlp_insights.environmental_strengths?.length || data.nlp_insights.environmental_weaknesses?.length) ? (
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle1" fontWeight="medium" gutterBottom>
                  Environmental Assessment
                </Typography>
                <List dense>
                  {data.nlp_insights.environmental_strengths?.map((s, idx) => (
                    <ListItem key={`env-s-${idx}`} disableGutters>
                      <ListItemIcon sx={{ minWidth: 36 }}>
                        <CheckIcon color="success" fontSize="small" />
                      </ListItemIcon>
                      <ListItemText primary={s} primaryTypographyProps={{ variant: 'body2' }} />
                    </ListItem>
                  ))}
                  {data.nlp_insights.environmental_weaknesses?.map((w, idx) => (
                    <ListItem key={`env-w-${idx}`} disableGutters>
                      <ListItemIcon sx={{ minWidth: 36 }}>
                        <ErrorIcon color="warning" fontSize="small" />
                      </ListItemIcon>
                      <ListItemText primary={w} primaryTypographyProps={{ variant: 'body2' }} />
                    </ListItem>
                  ))}
                </List>
              </Box>
            ) : null}

            {data.nlp_insights.inconsistencies && data.nlp_insights.inconsistencies.length > 0 && (
              <Box>
                <Typography variant="subtitle1" fontWeight="medium" gutterBottom>
                  Inconsistencies
                </Typography>
                <List dense>
                  {data.nlp_insights.inconsistencies.map((inc, idx) => (
                    <ListItem key={`inc-${idx}`} disableGutters>
                      <ListItemIcon sx={{ minWidth: 36 }}>
                        <WarningIcon color={inc.severity === 'high' ? 'error' : inc.severity === 'medium' ? 'warning' : 'info'} fontSize="small" />
                      </ListItemIcon>
                      <ListItemText
                        primary={inc.message}
                        secondary={inc.type}
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                      <Chip
                        label={(inc.severity || 'info').toUpperCase()}
                        size="small"
                        color={inc.severity === 'high' ? 'error' : inc.severity === 'medium' ? 'warning' : 'default'}
                      />
                    </ListItem>
                  ))}
                </List>
              </Box>
            )}
          </Box>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Report Sections */}
        {data.sections && data.sections.length > 0 && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Detailed Analysis
            </Typography>
            {data.sections.map((section, index) => (
              <Accordion
                key={index}
                expanded={expandedSection === `section${index}`}
                onChange={handleSectionChange(`section${index}`)}
                sx={{ mb: 1 }}
              >
                <AccordionSummary
                  expandIcon={<ExpandMoreIcon />}
                  sx={{
                    bgcolor: theme.palette.grey[50],
                    '&:hover': {
                      bgcolor: theme.palette.grey[100],
                    },
                  }}
                >
                  <Box display="flex" alignItems="center">
                    <ArrowRightIcon sx={{ mr: 1 }} />
                    <Typography variant="subtitle1" fontWeight="medium">
                      {section.title}
                    </Typography>
                  </Box>
                </AccordionSummary>
                <AccordionDetails>
                  <Box>{renderSection(section)}</Box>
                </AccordionDetails>
              </Accordion>
            ))}
          </Box>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Recommendations */}
        {recommendations.length > 0 && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Recommendations
            </Typography>
            <List dense>
              {recommendations.map((rec, index) => (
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

        {/* Generated Date */}
        {generatedDate && (
          <Box mt={2}>
            <Typography variant="caption" color="text.secondary">
              Generated on: {new Date(generatedDate).toLocaleString()}
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default ReportCard;
