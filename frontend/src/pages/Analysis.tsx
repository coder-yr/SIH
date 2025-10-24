import React, { useEffect, useState } from 'react'
import { 
  Box, Typography, Card, CardContent, CircularProgress, Alert, 
  Grid, LinearProgress, Divider, Chip, List, ListItem, ListItemText, 
  ListItemIcon, Paper, useTheme, Button
} from '@mui/material'
import { useTranslation } from 'react-i18next'
import { useParams } from 'react-router-dom'
import { useDispatch } from 'react-redux'

// Icons
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'
import PendingIcon from '@mui/icons-material/Pending'
import WarningIcon from '@mui/icons-material/Warning'
import RecommendIcon from '@mui/icons-material/Lightbulb'
import MissingIcon from '@mui/icons-material/RemoveCircle'

// API Service
import { AnalysisApi } from '../services/api'
import { analysisSuccess, setError as setGlobalError } from '../store/dprSlice'

// Score progress component
const ScoreProgress = ({ label, value, color }: { label: string, value: number, color: string }) => {
  return (
    <Box sx={{ mb: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
        <Typography variant="body2">{label}</Typography>
        <Typography variant="body2" fontWeight="bold">
          {Math.round(value)}%
        </Typography>
      </Box>
      <LinearProgress
        variant="determinate"
        value={value}
        sx={{
          height: 8,
          borderRadius: 4,
          backgroundColor: 'rgba(0,0,0,0.09)',
          '& .MuiLinearProgress-bar': {
            borderRadius: 4,
            backgroundColor: color,
          },
        }}
      />
    </Box>
  )
}

const Analysis = () => {
  const { t } = useTranslation()
  const { id } = useParams()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<any>(null)
  const dispatch = useDispatch()
  const theme = useTheme()

  const [retryCount, setRetryCount] = useState(0)
  const [pollingInterval, setPollingInterval] = useState<NodeJS.Timeout | null>(null)
  const maxRetries = 3
  const pollingTime = 5000 // 5 seconds

  // Helper function to get status icon and color
  const getStatusInfo = (status: string) => {
    switch(status) {
      case 'analyzed':
        return { icon: <CheckCircleIcon color="success" />, color: theme.palette.success.main, text: t('analysis.status.analyzed') };
      case 'processing':
        return { icon: <PendingIcon color="info" />, color: theme.palette.info.main, text: t('analysis.status.processing') };
      case 'error':
        return { icon: <ErrorIcon color="error" />, color: theme.palette.error.main, text: t('analysis.status.error') };
      case 'uploaded':
        return { icon: <PendingIcon color="warning" />, color: theme.palette.warning.main, text: t('analysis.status.uploaded') };
      case 'not_found':
        return { icon: <WarningIcon color="warning" />, color: theme.palette.warning.main, text: t('analysis.status.notFound') };
      default:
        return { icon: <WarningIcon />, color: 'gray', text: status };
    }
  };

  // Function to fetch analysis data
  const fetchAnalysisData = () => {
    if (!id) return Promise.reject(new Error('No document ID provided'))
    
    return AnalysisApi.getStatus(id)
      .then(data => {
        setResult(data)
        setLoading(false)
        
        // Reset retry count on success
        setRetryCount(0)
        
        // If analysis complete, update Redux store
        if (data.status === 'analyzed' && data.results) {
          dispatch(analysisSuccess({
            id: id,
            document_id: id,
            completeness_score: data.results.completeness_score,
            technical_feasibility_score: data.results.technical_feasibility_score,
            compliance_score: data.results.compliance_score,
            overall_score: data.results.overall_score,
            missing_sections: data.results.missing_sections,
            inconsistencies: data.results.inconsistencies || [],
            recommendations: data.results.recommendations,
            created_at: new Date().toISOString()
          }))
          
          // Clear polling if analysis is complete
          if (pollingInterval) {
            clearInterval(pollingInterval)
            setPollingInterval(null)
          }
        }
        
        return data
      })
      .catch(err => {
        // Handle network errors
        if (!navigator.onLine) {
          setError(t('common.networkError'))
        } else if (retryCount < maxRetries) {
          // Auto-retry up to maxRetries times
          setRetryCount(prevCount => prevCount + 1)
          setTimeout(() => fetchAnalysisData(), 2000) // Wait 2 seconds before retrying
          setError(t('analysis.retrying', { count: retryCount + 1, max: maxRetries }))
        } else {
          // Give up after maxRetries
          setError(`${t('analysis.fetchError')}: ${err.message}`)
          dispatch(setGlobalError(err.message))
          setLoading(false)
          
          // Clear polling if error
          if (pollingInterval) {
            clearInterval(pollingInterval)
            setPollingInterval(null)
          }
        }
        
        return Promise.reject(err)
      })
  }
  
  useEffect(() => {
    if (!id) return
    
    setLoading(true)
    setError('')
    
    // Initial fetch
    fetchAnalysisData().then(data => {
      // Start polling if status is "processing" or "uploaded"
      if (data && (data.status === 'processing' || data.status === 'uploaded')) {
        const interval = setInterval(() => {
          fetchAnalysisData().catch(() => {}) // Silently catch errors during polling
        }, pollingTime)
        
        setPollingInterval(interval)
      }
    }).catch(() => {}) // Initial error is handled in fetchAnalysisData
    
    // Clean up polling on unmount
    return () => {
      if (pollingInterval) {
        clearInterval(pollingInterval)
      }
    }
  }, [id, dispatch, t, pollingInterval])

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        {t('analysis.title')}
      </Typography>

      {/* Loading State */}
      {loading && (
        <Box display="flex" flexDirection="column" alignItems="center" my={4}>
          <CircularProgress sx={{ mb: 2 }} />
          {retryCount > 0 && (
            <Typography variant="body2" color="text.secondary">
              {t('analysis.attemptingRetry', { count: retryCount, max: maxRetries })}
            </Typography>
          )}
        </Box>
      )}
      
      {/* Error State */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ mb: 3 }}
          action={
            <Button 
              color="inherit" 
              size="small" 
              onClick={() => {
                setRetryCount(0);
                setLoading(true);
                setError('');
                fetchAnalysisData();
              }}
            >
              {t('common.retry')}
            </Button>
          }
        >
          {error}
        </Alert>
      )}
      
      {/* Analysis Results */}
      {!loading && !error && result && (
        <Grid container spacing={3}>
          {/* Status Card */}
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Box display="flex" alignItems="center">
                  <Box mr={1}>
                    {getStatusInfo(result.status).icon}
                  </Box>
                  <Typography variant="h6">
                    Document ID: {result.document_id}
                  </Typography>
                </Box>
                <Box mt={1} display="flex" alignItems="center">
                  <Chip 
                    label={getStatusInfo(result.status).text}
                    sx={{
                      bgcolor: getStatusInfo(result.status).color,
                      color: '#fff',
                      fontWeight: 'bold'
                    }}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
          
          {/* Analysis Results Card - Show only if analyzed */}
          {result.status === 'analyzed' && result.results && (
            <>
              {/* Score Overview */}
              <Grid item xs={12} md={6}>
                <Card sx={{ height: '100%' }}>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      {t('analysis.scoreOverview')}
                    </Typography>
                    <Box mb={3}>
                      <Typography variant="body2">
                        {t('analysis.overallScore')}
                      </Typography>
                      <Typography variant="h3" color="primary" fontWeight="bold">
                        {Math.round(result.results.overall_score)}%
                      </Typography>
                    </Box>
                    <Divider sx={{ my: 2 }} />
                    <Box mt={2}>
                      <ScoreProgress 
                        label={t('analysis.completenessScore')} 
                        value={result.results.completeness_score} 
                        color={theme.palette.success.main} 
                      />
                      <ScoreProgress 
                        label={t('analysis.technicalScore')} 
                        value={result.results.technical_feasibility_score} 
                        color={theme.palette.info.main} 
                      />
                      <ScoreProgress 
                        label={t('analysis.complianceScore')} 
                        value={result.results.compliance_score} 
                        color={theme.palette.warning.main} 
                      />
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              {/* Recommendations and Issues */}
              <Grid item xs={12} md={6}>
                <Card sx={{ height: '100%' }}>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      {t('analysis.recommendations')}
                    </Typography>
                    <List>
                      {result.results.recommendations.map((rec: string, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemIcon sx={{ minWidth: '40px' }}>
                            <RecommendIcon color="primary" />
                          </ListItemIcon>
                          <ListItemText primary={rec} />
                        </ListItem>
                      ))}
                    </List>
                    
                    {result.results.missing_sections && result.results.missing_sections.length > 0 && (
                      <>
                        <Divider sx={{ my: 2 }} />
                        <Typography variant="h6" gutterBottom>
                          {t('analysis.missingSections')}
                        </Typography>
                        <List>
                          {result.results.missing_sections.map((section: string, idx: number) => (
                            <ListItem key={idx}>
                              <ListItemIcon sx={{ minWidth: '40px' }}>
                                <MissingIcon color="error" />
                              </ListItemIcon>
                              <ListItemText primary={section} />
                            </ListItem>
                          ))}
                        </List>
                      </>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            </>
          )}
          
          {/* Processing State */}
          {result.status === 'processing' && (
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Box display="flex" flexDirection="column" alignItems="center" p={3}>
                    <CircularProgress sx={{ mb: 2 }} />
                    <Typography variant="h6">{t('analysis.processingMessage')}</Typography>
                    <Typography color="text.secondary" align="center" sx={{ mt: 1 }}>
                      {t('analysis.processingDescription')}
                    </Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          )}
          
          {/* Error State */}
          {result.status === 'error' && (
            <Grid item xs={12}>
              <Alert severity="error" sx={{ mb: 3 }}>
                <Typography variant="subtitle1">{t('analysis.errorOccurred')}</Typography>
                <Typography variant="body2">{result.error}</Typography>
              </Alert>
            </Grid>
          )}
        </Grid>
      )}
      
      {/* No Result State */}
      {!loading && !error && !result && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <Typography variant="body1" color="text.secondary">
            {t('analysis.noResultsFound')}
          </Typography>
        </Paper>
      )}
    </Box>
  );
}

export default Analysis