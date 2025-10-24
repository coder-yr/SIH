import React, { useState, useEffect } from 'react'
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  Button,
  Chip,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  IconButton,
  Paper,
  Divider,
  useTheme,
} from '@mui/material'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import {
  TrendingUp,
  TrendingDown,
  CloudUpload,
  Assessment,
  Security,
  Description,
  Visibility,
  MoreVert,
  CheckCircle,
  Warning,
  Error as ErrorIcon,
  Schedule,
} from '@mui/icons-material'

// Chart placeholder - you can replace with recharts or chart.js
const MiniChart = ({ data, color }: { data: number[]; color: string }) => {
  const max = Math.max(...data)
  const normalized = data.map(d => (d / max) * 100)
  
  return (
    <Box sx={{ display: 'flex', alignItems: 'flex-end', gap: 0.5, height: 40 }}>
      {normalized.map((value, i) => (
        <Box
          key={i}
          sx={{
            flex: 1,
            height: `${value}%`,
            bgcolor: color,
            opacity: 0.7,
            borderRadius: 0.5,
            transition: 'all 0.3s',
            '&:hover': { opacity: 1 },
          }}
        />
      ))}
    </Box>
  )
}

interface StatCardProps {
  title: string
  value: string | number
  change: number
  icon: React.ReactNode
  color: string
  chartData: number[]
}

const StatCard = ({ title, value, change, icon, color, chartData }: StatCardProps) => {
  const isPositive = change >= 0
  
  return (
    <Card sx={{ height: '100%', position: 'relative', overflow: 'visible' }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
          <Box>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4" component="div" fontWeight="bold">
              {value}
            </Typography>
          </Box>
          <Avatar sx={{ bgcolor: `${color}20`, color: color }}>
            {icon}
          </Avatar>
        </Box>
        
        <Box display="flex" alignItems="center" gap={1} mb={1}>
          {isPositive ? (
            <TrendingUp fontSize="small" sx={{ color: 'success.main' }} />
          ) : (
            <TrendingDown fontSize="small" sx={{ color: 'error.main' }} />
          )}
          <Typography
            variant="body2"
            sx={{ color: isPositive ? 'success.main' : 'error.main', fontWeight: 'medium' }}
          >
            {isPositive ? '+' : ''}{change}%
          </Typography>
          <Typography variant="body2" color="text.secondary">
            vs last month
          </Typography>
        </Box>
        
        <MiniChart data={chartData} color={color} />
      </CardContent>
    </Card>
  )
}

const Dashboard = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const theme = useTheme()
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Simulate data loading
    setTimeout(() => setLoading(false), 1000)
  }, [])

  const stats = [
    {
      title: t('dashboard.totalDocuments'),
      value: 152,
      change: 12.5,
      icon: <Description />,
      color: theme.palette.primary.main,
      chartData: [45, 52, 48, 56, 62, 58, 65],
    },
    {
      title: t('dashboard.pendingAnalysis'),
      value: 23,
      change: -8.2,
      icon: <Schedule />,
      color: theme.palette.warning.main,
      chartData: [30, 28, 32, 27, 25, 24, 23],
    },
    {
      title: t('dashboard.completedAnalysis'),
      value: 129,
      change: 18.3,
      icon: <CheckCircle />,
      color: theme.palette.success.main,
      chartData: [85, 92, 88, 95, 102, 108, 115],
    },
    {
      title: t('dashboard.highRiskProjects'),
      value: 7,
      change: -12.5,
      icon: <Warning />,
      color: theme.palette.error.main,
      chartData: [12, 11, 10, 9, 8, 8, 7],
    },
  ]

  const recentDocuments = [
    {
      id: 'doc-001',
      title: 'Road Construction Project - NH47',
      status: 'analyzed',
      score: 87,
      date: '2 hours ago',
      risk: 'low',
    },
    {
      id: 'doc-002',
      title: 'Bridge Development - Brahmaputra',
      status: 'processing',
      score: null,
      date: '5 hours ago',
      risk: null,
    },
    {
      id: 'doc-003',
      title: 'Water Supply System - Guwahati',
      status: 'analyzed',
      score: 72,
      date: '1 day ago',
      risk: 'moderate',
    },
    {
      id: 'doc-004',
      title: 'Airport Expansion - Lokpriya Gopinath',
      status: 'analyzed',
      score: 65,
      date: '2 days ago',
      risk: 'high',
    },
  ]

  const quickActions = [
    {
      title: 'Upload New DPR',
      description: 'Upload and analyze a new document',
      icon: <CloudUpload />,
      color: theme.palette.primary.main,
      action: () => navigate('/upload'),
    },
    {
      title: 'View Reports',
      description: 'Access all analysis reports',
      icon: <Assessment />,
      color: theme.palette.info.main,
      action: () => navigate('/reports'),
    },
    {
      title: 'Risk Assessment',
      description: 'Review high-risk projects',
      icon: <Security />,
      color: theme.palette.error.main,
      action: () => navigate('/reports?filter=high-risk'),
    },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'analyzed':
        return 'success'
      case 'processing':
        return 'info'
      case 'error':
        return 'error'
      default:
        return 'default'
    }
  }

  const getRiskColor = (risk: string | null) => {
    if (!risk) return 'default'
    switch (risk) {
      case 'low':
        return 'success'
      case 'moderate':
        return 'warning'
      case 'high':
        return 'error'
      default:
        return 'default'
    }
  }

  if (loading) {
    return (
      <Box sx={{ p: 3, width: '100%' }}>
        <LinearProgress />
      </Box>
    )
  }

  return (
    <Box sx={{ p: { xs: 2, sm: 3 }, width: '100%', maxWidth: '100%' }}>
      {/* Header */}
      <Box mb={4}>
        <Typography
          variant="h4"
          component="h1"
          fontWeight="bold"
          gutterBottom
          sx={{ fontSize: { xs: '1.5rem', sm: '2rem', md: '2.125rem' } }}
        >
          {t('dashboard.welcome')}
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Monitor and manage your DPR analysis projects
        </Typography>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {stats.map((stat, index) => (
          <Grid item xs={12} sm={6} lg={3} key={index}>
            <StatCard {...stat} />
          </Grid>
        ))}
      </Grid>

      {/* Main Content */}
      <Grid container spacing={3}>
        {/* Recent Documents */}
        <Grid item xs={12} lg={8}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                <Typography variant="h6" fontWeight="bold">
                  Recent Documents
                </Typography>
                <Button size="small" onClick={() => navigate('/reports')}>
                  View All
                </Button>
              </Box>

              <List>
                {recentDocuments.map((doc, index) => (
                  <React.Fragment key={doc.id}>
                    <ListItem
                      alignItems="flex-start"
                      secondaryAction={
                        <IconButton edge="end">
                          <MoreVert />
                        </IconButton>
                      }
                      sx={{
                        cursor: 'pointer',
                        '&:hover': { bgcolor: 'action.hover' },
                        borderRadius: 1,
                      }}
                      onClick={() => navigate(`/analysis/${doc.id}`)}
                    >
                      <ListItemAvatar>
                        <Avatar sx={{ bgcolor: 'primary.main' }}>
                          <Description />
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={
                          <Box display="flex" alignItems="center" gap={1}>
                            <Typography variant="subtitle2" fontWeight="medium">
                              {doc.title}
                            </Typography>
                            <Chip
                              label={doc.status}
                              size="small"
                              color={getStatusColor(doc.status) as any}
                              variant="outlined"
                            />
                            {doc.risk && (
                              <Chip
                                label={`${doc.risk} risk`}
                                size="small"
                                color={getRiskColor(doc.risk) as any}
                              />
                            )}
                          </Box>
                        }
                        secondary={`Score: ${doc.score ?? 'N/A'} - ${doc.date}`}
                      />
                    </ListItem>
                    {index < recentDocuments.length - 1 && <Divider variant="inset" component="li" />}
                  </React.Fragment>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Quick Actions & Analysis Overview */}
        <Grid item xs={12} lg={4}>
          {/* Quick Actions */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight="bold" gutterBottom>
                Quick Actions
              </Typography>
              <Box display="flex" flexDirection="column" gap={1.5}>
                {quickActions.map((action, index) => (
                  <Paper
                    key={index}
                    sx={{
                      p: 2,
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                      '&:hover': {
                        transform: 'translateY(-2px)',
                        boxShadow: 3,
                      },
                    }}
                    onClick={action.action}
                  >
                    <Box display="flex" gap={2} alignItems="center">
                      <Avatar sx={{ bgcolor: `${action.color}20`, color: action.color }}>
                        {action.icon}
                      </Avatar>
                      <Box flex={1}>
                        <Typography variant="subtitle2" fontWeight="medium">
                          {action.title}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {action.description}
                        </Typography>
                      </Box>
                    </Box>
                  </Paper>
                ))}
              </Box>
            </CardContent>
          </Card>

          {/* Analysis Overview */}
          <Card>
            <CardContent>
              <Typography variant="h6" fontWeight="bold" gutterBottom>
                {t('dashboard.analysisOverview')}
              </Typography>
              
              <Box sx={{ mt: 2 }}>
                <Box mb={3}>
                  <Box display="flex" justifyContent="space-between" mb={0.5}>
                    <Typography variant="body2" color="text.secondary">
                      Avg Completeness
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      87%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={87}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: 'rgba(0,0,0,0.1)',
                      '& .MuiLinearProgress-bar': {
                        borderRadius: 4,
                        bgcolor: theme.palette.success.main,
                      },
                    }}
                  />
                </Box>

                <Box mb={3}>
                  <Box display="flex" justifyContent="space-between" mb={0.5}>
                    <Typography variant="body2" color="text.secondary">
                      Avg Technical Feasibility
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      82%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={82}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: 'rgba(0,0,0,0.1)',
                      '& .MuiLinearProgress-bar': {
                        borderRadius: 4,
                        bgcolor: theme.palette.info.main,
                      },
                    }}
                  />
                </Box>

                <Box>
                  <Box display="flex" justifyContent="space-between" mb={0.5}>
                    <Typography variant="body2" color="text.secondary">
                      Avg Compliance
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      79%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={79}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: 'rgba(0,0,0,0.1)',
                      '& .MuiLinearProgress-bar': {
                        borderRadius: 4,
                        bgcolor: theme.palette.warning.main,
                      },
                    }}
                  />
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}

export default Dashboard