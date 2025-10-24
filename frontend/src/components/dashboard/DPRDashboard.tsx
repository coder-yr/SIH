import React, { useEffect, useState } from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  Typography, 
  CircularProgress,
  Divider,
  Chip,
  Paper,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Alert,
  Tabs,
  Tab
} from '@mui/material';
import { 
  Assessment as AssessmentIcon, 
  Warning as WarningIcon, 
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  Timeline as TimelineIcon,
  BarChart as BarChartIcon,
  PieChart as PieChartIcon
} from '@mui/icons-material';
import { Line, Bar, Pie } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Title, Tooltip, Legend } from 'chart.js';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

interface RiskScore {
  category: string;
  score: number;
  trend?: 'up' | 'down' | 'stable';
}

interface RiskFactor {
  description: string;
  severity: 'low' | 'medium' | 'high';
  mitigation: string;
}

interface DPRDashboardProps {
  dprData: any; // Replace with your DPR data type
  riskScores: RiskScore[];
  riskFactors: RiskFactor[];
  loading?: boolean;
  error?: string | null;
}\n
const DPRDashboard: React.FC<DPRDashboardProps> = ({
  dprData,
  riskScores = [],
  riskFactors = [],
  loading = false,
  error = null
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [timeRange, setTimeRange] = useState('30d');

  // Sample data - replace with actual data from props
  const sampleRiskScores: RiskScore[] = [
    { category: 'Cost Overrun', score: 0.65, trend: 'up' },
    { category: 'Schedule Delay', score: 0.45, trend: 'stable' },
    { category: 'Technical Risk', score: 0.35, trend: 'down' },
    { category: 'Regulatory', score: 0.25, trend: 'stable' },
    { category: 'Environmental', score: 0.55, trend: 'up' },
  ];

  const sampleRiskFactors: RiskFactor[] = [
    { 
      description: 'Land acquisition delays due to local disputes', 
      severity: 'high',
      mitigation: 'Initiate early community engagement and alternative site assessment'
    },
    { 
      description: 'Monsoon impact on construction schedule', 
      severity: 'medium',
      mitigation: 'Adjust project timeline to account for seasonal weather patterns'
    },
  ];

  // Use sample data if no props provided
  const displayRiskScores = riskScores.length > 0 ? riskScores : sampleRiskScores;
  const displayRiskFactors = riskFactors.length > 0 ? riskFactors : sampleRiskFactors;

  // Prepare chart data
  const riskTrendData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        label: 'Overall Risk',
        data: [65, 59, 80, 81, 56, 55],
        borderColor: 'rgb(75, 192, 192)',
        tension: 0.1,
      },
    ],
  };

  const riskDistributionData = {
    labels: displayRiskScores.map(r => r.category),
    datasets: [
      {
        label: 'Risk Score',
        data: displayRiskScores.map(r => r.score * 100),
        backgroundColor: [
          'rgba(255, 99, 132, 0.6)',
          'rgba(54, 162, 235, 0.6)',
          'rgba(255, 206, 86, 0.6)',
          'rgba(75, 192, 192, 0.6)',
          'rgba(153, 102, 255, 0.6)',
        ],
        borderColor: [
          'rgba(255, 99, 132, 1)',
          'rgba(54, 162, 235, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(75, 192, 192, 1)',
          'rgba(153, 102, 255, 1)',
        ],
        borderWidth: 1,
      },
    ],
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'info';
    }
  };

  const getTrendIcon = (trend?: string) => {
    if (trend === 'up') return <span style={{ color: '#f44336' }}>↑</span>;
    if (trend === 'down') return <span style={{ color: '#4caf50' }}>↓</span>;
    return <span style={{ color: '#ff9800' }}>→</span>;
  };

  const renderRiskScoreCard = (risk: RiskScore) => (
    <Grid item xs={12} sm={6} md={4} lg={2.4} key={risk.category}>
      <Card elevation={3}>
        <CardContent>
          <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
            <Typography variant="subtitle2" color="textSecondary">
              {risk.category}
            </Typography>
            {risk.trend && (
              <Box>
                {getTrendIcon(risk.trend)}
              </Box>
            )}
          </Box>
          <Box display="flex" alignItems="flex-end" mt={1}>
            <Typography variant="h4" component="div">
              {Math.round(risk.score * 100)}%
            </Typography>
            <Box flexGrow={1} />
            <Box 
              width={40} 
              height={40} 
              bgcolor={risk.score > 0.7 ? 'error.light' : risk.score > 0.4 ? 'warning.light' : 'success.light'}
              borderRadius="50%"
              display="flex"
              alignItems="center"
              justifyContent="center"
            >
              {risk.score > 0.7 ? 
                <WarningIcon color="error" fontSize="small" /> : 
                risk.score > 0.4 ? 
                <InfoIcon color="warning" fontSize="small" /> :
                <CheckCircleIcon color="success" fontSize="small" />
              }
            </Box>
          </Box>
          <Box mt={1}>
            <Box 
              bgcolor="divider" 
              height={8} 
              borderRadius={4} 
              overflow="hidden"
            >
              <Box 
                width={`${risk.score * 100}%`} 
                height="100%"
                bgcolor={
                  risk.score > 0.7 ? 'error.main' : 
                  risk.score > 0.4 ? 'warning.main' : 'success.main'
                }
              />
            </Box>
          </Box>
        </CardContent>
      </Card>
    </Grid>
  );

  const renderRiskFactorItem = (factor: RiskFactor, index: number) => (
    <React.Fragment key={index}>
      <ListItem alignItems="flex-start">
        <ListItemIcon>
          {factor.severity === 'high' ? 
            <ErrorIcon color="error" /> : 
            factor.severity === 'medium' ? 
            <WarningIcon color="warning" /> : 
            <CheckCircleIcon color="success" />
          }
        </ListItemIcon>
        <ListItemText
          primary={
            <React.Fragment>
              <Typography component="span" variant="subtitle2">
                {factor.description}
              </Typography>
              <Chip 
                label={factor.severity.toUpperCase()} 
                size="small" 
                color={getSeverityColor(factor.severity)}
                sx={{ ml: 1, fontSize: '0.6rem', height: 20 }}
              />
            </React.Fragment>
          }
          secondary={
            <React.Fragment>
              <Typography
                component="span"
                variant="body2"
                color="text.primary"
              >
                Recommended Mitigation:
              </Typography>
              {' '}{factor.mitigation}
            </React.Fragment>
          }
        />
      </ListItem>
      {index < displayRiskFactors.length - 1 && <Divider variant="inset" component="li" />}
    </React.Fragment>
  );

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="50vh">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ my: 2 }}>
        Error loading dashboard data: {error}
      </Alert>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box mb={4}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h5" component="h1">
            DPR Risk Assessment Dashboard
          </Typography>
          <Box>
            <Tabs 
              value={timeRange} 
              onChange={(e, newValue) => setTimeRange(newValue)}
              textColor="primary"
              indicatorColor="primary"
              sx={{ minHeight: 36 }}
            >
              <Tab label="7D" value="7d" sx={{ minHeight: 36, py: 0.5 }} />
              <Tab label="30D" value="30d" sx={{ minHeight: 36, py: 0.5 }} />
              <Tab label="90D" value="90d" sx={{ minHeight: 36, py: 0.5 }} />
              <Tab label="1Y" value="1y" sx={{ minHeight: 36, py: 0.5 }} />
            </Tabs>
          </Box>
        </Box>
        <Divider />
      </Box>

      {/* Risk Score Cards */}
      <Grid container spacing={2} mb={4}>
        {displayRiskScores.map(renderRiskScoreCard)}
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3} mb={4}>
        {/* Risk Trend */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 2, height: '100%' }}>
            <Box display="flex" alignItems="center" mb={2}>
              <TimelineIcon color="primary" sx={{ mr: 1 }} />
              <Typography variant="h6">Risk Trend</Typography>
            </Box>
            <Box height={300}>
              <Line 
                data={riskTrendData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  scales: {
                    y: {
                      beginAtZero: true,
                      max: 100,
                      ticks: {
                        callback: (value) => `${value}%`
                      }
                    }
                  },
                  plugins: {
                    legend: {
                      position: 'top' as const,
                    },
                    tooltip: {
                      callbacks: {
                        label: (context) => `Risk: ${context.parsed.y}%`
                      }
                    }
                  }
                }}
              />
            </Box>
          </Paper>
        </Grid>

        {/* Risk Distribution */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, height: '100%' }}>
            <Box display="flex" alignItems="center" mb={2}>
              <PieChartIcon color="primary" sx={{ mr: 1 }} />
              <Typography variant="h6">Risk Distribution</Typography>
            </Box>
            <Box height={300}>
              <Pie 
                data={riskDistributionData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      position: 'right' as const,
                    },
                    tooltip: {
                      callbacks: {
                        label: (context) => {
                          const label = context.label || '';
                          const value = context.raw as number;
                          return `${label}: ${value.toFixed(1)}%`;
                        }
                      }
                    }
                  }
                }}
              />
            </Box>
          </Paper>
        </Grid>
      </Grid>

      {/* Risk Factors */}
      <Paper sx={{ p: 2, mb: 4 }}>
        <Box display="flex" alignItems="center" mb={2}>
          <WarningIcon color="warning" sx={{ mr: 1 }} />
          <Typography variant="h6">Identified Risk Factors</Typography>
        </Box>
        <List>
          {displayRiskFactors.map((factor, index) => renderRiskFactorItem(factor, index))}
        </List>
      </Paper>

      {/* Recommendations */}
      <Paper sx={{ p: 2 }}>
        <Box display="flex" alignItems="center" mb={2}>
          <AssessmentIcon color="primary" sx={{ mr: 1 }} />
          <Typography variant="h6">Recommendations</Typography>
        </Box>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Card variant="outlined">
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  High Priority
                </Typography>
                <List dense>
                  <ListItem>
                    <ListItemIcon>
                      <ErrorIcon color="error" />
                    </ListItemIcon>
                    <ListItemText 
                      primary="Accelerate land acquisition process" 
                      secondary="Engage with local authorities and community leaders to resolve disputes"
                    />
                  </ListItem>
                  <Divider component="li" />
                  <ListItem>
                    <ListItemIcon>
                      <ErrorIcon color="error" />
                    </ListItemIcon>
                    <ListItemText 
                      primary="Review and adjust project budget" 
                      secondary="Consider adding 15-20% contingency for material cost fluctuations"
                    />
                  </ListItem>
                </List>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card variant="outlined">
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  Medium Priority
                </Typography>
                <List dense>
                  <ListItem>
                    <ListItemIcon>
                      <WarningIcon color="warning" />
                    </ListItemIcon>
                    <ListItemText 
                      primary="Update project timeline" 
                      secondary="Account for monsoon season in construction schedule"
                    />
                  </ListItem>
                  <Divider component="li" />
                  <ListItem>
                    <ListItemIcon>
                      <WarningIcon color="warning" />
                    </ListItemIcon>
                    <ListItemText 
                      primary="Enhance monitoring" 
                      secondary="Implement weekly progress tracking and reporting"
                    />
                  </ListItem>
                </List>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default DPRDashboard;
