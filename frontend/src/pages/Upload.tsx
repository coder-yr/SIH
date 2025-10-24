import React, { useState, useCallback } from 'react'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  TextField,
  Grid,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Paper,
  LinearProgress,
  Chip,
  IconButton,
  Alert,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  Stepper,
  Step,
  StepLabel,
  CircularProgress,
  useTheme,
} from '@mui/material'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import {
  CloudUpload,
  InsertDriveFile,
  Close,
  CheckCircle,
  Error as ErrorIcon,
} from '@mui/icons-material'
import { DocumentApi } from '../services/api'

const Upload = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const theme = useTheme()

  const [activeStep, setActiveStep] = useState(0)
  const [files, setFiles] = useState<File[]>([])
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const [uploadedDocId, setUploadedDocId] = useState<string | null>(null)

  // Form state
  const [projectDetails, setProjectDetails] = useState({
    projectType: '',
    projectTitle: '',
    state: '',
    district: '',
    estimatedCost: '',
    duration: '',
    description: '',
  })

  const steps = ['Upload Document', 'Project Details', 'Review & Submit']

  const states = [
    'Arunachal Pradesh',
    'Assam',
    'Manipur',
    'Meghalaya',
    'Mizoram',
    'Nagaland',
    'Sikkim',
    'Tripura',
  ]

  const projectTypes = [
    'Road Construction',
    'Bridge Development',
    'Water Supply',
    'Power Generation',
    'Education Infrastructure',
    'Healthcare Facility',
    'Tourism Development',
    'Agriculture Infrastructure',
    'Other',
  ]

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    setError(null)

    const droppedFiles = Array.from(e.dataTransfer.files)
    validateAndAddFiles(droppedFiles)
  }, [])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    setError(null)
    if (e.target.files) {
      const selectedFiles = Array.from(e.target.files)
      validateAndAddFiles(selectedFiles)
    }
  }

  const validateAndAddFiles = (newFiles: File[]) => {
    const maxSize = 50 * 1024 * 1024 // 50MB
    const validTypes = [
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    ]

    const validFiles: File[] = []
    const errors: string[] = []

    newFiles.forEach((file) => {
      if (!validTypes.includes(file.type)) {
        errors.push(`${file.name}: Invalid file type. Only PDF, DOC, DOCX allowed.`)
      } else if (file.size > maxSize) {
        errors.push(`${file.name}: File too large. Maximum size is 50MB.`)
      } else {
        validFiles.push(file)
      }
    })

    if (errors.length > 0) {
      setError(errors.join(' '))
    }

    if (validFiles.length > 0) {
      setFiles((prev) => [...prev, ...validFiles])
      if (activeStep === 0) {
        setActiveStep(1)
      }
    }
  }

  const removeFile = (index: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== index))
    if (files.length === 1) {
      setActiveStep(0)
    }
  }

  const handleNext = () => {
    if (activeStep === 0 && files.length === 0) {
      setError('Please upload at least one file')
      return
    }

    if (activeStep === 1) {
      // Validate project details
      if (!projectDetails.projectTitle || !projectDetails.projectType) {
        setError('Please fill in required fields (Title and Type)')
        return
      }
    }

    setError(null)
    setActiveStep((prev) => prev + 1)
  }

  const handleBack = () => {
    setError(null)
    setActiveStep((prev) => prev - 1)
  }

  const handleSubmit = async () => {
    setUploading(true)
    setError(null)
    setUploadProgress(0)

    try {
      const formData = new FormData()
      
      // Add single file (backend expects 'file' not 'files')
      if (files.length > 0) {
        formData.append('file', files[0])
      }

      // Add metadata with correct field names for backend
      if (projectDetails.projectTitle) {
        formData.append('title', projectDetails.projectTitle)
      }
      if (projectDetails.description) {
        formData.append('description', projectDetails.description)
      }
      if (projectDetails.projectType) {
        formData.append('project_type', projectDetails.projectType)
      }
      if (projectDetails.state) {
        formData.append('state', projectDetails.state)
      }
      if (projectDetails.district) {
        formData.append('district', projectDetails.district)
      }
      if (projectDetails.estimatedCost) {
        formData.append('estimated_cost', projectDetails.estimatedCost)
      }
      if (projectDetails.duration) {
        formData.append('project_duration', projectDetails.duration)
      }

      const result = await DocumentApi.upload(
        formData,
        (progress) => setUploadProgress(progress)
      )

      setSuccess(true)
      // Backend returns document_id not result.document.id
      const docId = result.document_id || result.document?.id || null
      setUploadedDocId(docId)
      
      // Auto redirect after 3 seconds
      setTimeout(() => {
        if (docId) {
          navigate(`/analysis/${docId}`)
        } else {
          navigate('/dashboard')
        }
      }, 3000)
    } catch (err: any) {
      setError(err.message || 'Upload failed. Please try again.')
      setUploading(false)
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  return (
    <Box sx={{ p: { xs: 2, sm: 3 }, width: '100%', maxWidth: 1200, margin: '0 auto' }}>
      <Typography
        variant="h4"
        component="h1"
        fontWeight="bold"
        gutterBottom
        sx={{ fontSize: { xs: '1.5rem', sm: '2rem', md: '2.125rem' } }}
      >
        {t('upload.title')}
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Upload your DPR documents for comprehensive analysis
      </Typography>

      {/* Stepper */}
      <Box sx={{ mb: 4 }}>
        <Stepper activeStep={activeStep} alternativeLabel>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>
      </Box>

      {/* Error Alert */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* Success Alert */}
      {success && (
        <Alert severity="success" sx={{ mb: 3 }} icon={<CheckCircle />}>
          Document uploaded successfully! Redirecting to analysis...
        </Alert>
      )}

      {/* Step Content */}
      {activeStep === 0 && (
        <Card>
          <CardContent>
            <Paper
              sx={{
                p: 4,
                border: `2px dashed ${dragActive ? theme.palette.primary.main : theme.palette.grey[300]}`,
                bgcolor: dragActive ? `${theme.palette.primary.main}10` : 'transparent',
                textAlign: 'center',
                cursor: 'pointer',
                transition: 'all 0.3s',
                '&:hover': {
                  borderColor: theme.palette.primary.main,
                  bgcolor: `${theme.palette.primary.main}05`,
                },
              }}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              onClick={() => document.getElementById('file-input')?.click()}
            >
              <input
                id="file-input"
                type="file"
                multiple
                accept=".pdf,.doc,.docx"
                style={{ display: 'none' }}
                onChange={handleFileSelect}
              />
              <CloudUpload sx={{ fontSize: 64, color: theme.palette.primary.main, mb: 2 }} />
              <Typography variant="h6" gutterBottom>
                {t('upload.dragAndDrop')}
              </Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                {t('upload.supportedFormats')}
              </Typography>
              <Button variant="contained" component="span">
                Select Files
              </Button>
            </Paper>

            {/* File List */}
            {files.length > 0 && (
              <Box sx={{ mt: 3 }}>
                <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                  Selected Files ({files.length})
                </Typography>
                <List>
                  {files.map((file, index) => (
                    <ListItem
                      key={index}
                      sx={{
                        border: 1,
                        borderColor: 'divider',
                        borderRadius: 1,
                        mb: 1,
                      }}
                    >
                      <InsertDriveFile sx={{ mr: 2, color: 'primary.main' }} />
                      <ListItemText
                        primary={file.name}
                        secondary={formatFileSize(file.size)}
                      />
                      <ListItemSecondaryAction>
                        <IconButton edge="end" onClick={() => removeFile(index)}>
                          <Close />
                        </IconButton>
                      </ListItemSecondaryAction>
                    </ListItem>
                  ))}
                </List>
              </Box>
            )}
          </CardContent>
        </Card>
      )}

      {activeStep === 1 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              {t('upload.projectDetails')}
            </Typography>
            <Grid container spacing={3} sx={{ mt: 1 }}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  required
                  label={t('upload.projectTitle')}
                  value={projectDetails.projectTitle}
                  onChange={(e) =>
                    setProjectDetails({ ...projectDetails, projectTitle: e.target.value })
                  }
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth required>
                  <InputLabel>{t('upload.projectType')}</InputLabel>
                  <Select
                    value={projectDetails.projectType}
                    label={t('upload.projectType')}
                    onChange={(e) =>
                      setProjectDetails({ ...projectDetails, projectType: e.target.value })
                    }
                  >
                    {projectTypes.map((type) => (
                      <MenuItem key={type} value={type}>
                        {type}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth>
                  <InputLabel>{t('upload.state')}</InputLabel>
                  <Select
                    value={projectDetails.state}
                    label={t('upload.state')}
                    onChange={(e) =>
                      setProjectDetails({ ...projectDetails, state: e.target.value })
                    }
                  >
                    {states.map((state) => (
                      <MenuItem key={state} value={state}>
                        {state}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label={t('upload.district')}
                  value={projectDetails.district}
                  onChange={(e) =>
                    setProjectDetails({ ...projectDetails, district: e.target.value })
                  }
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label={t('upload.estimatedCost')}
                  type="number"
                  value={projectDetails.estimatedCost}
                  onChange={(e) =>
                    setProjectDetails({ ...projectDetails, estimatedCost: e.target.value })
                  }
                  InputProps={{
                    startAdornment: <Typography sx={{ mr: 1 }}>₹</Typography>,
                  }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label={t('upload.duration')}
                  type="number"
                  value={projectDetails.duration}
                  onChange={(e) =>
                    setProjectDetails({ ...projectDetails, duration: e.target.value })
                  }
                  InputProps={{
                    endAdornment: <Typography sx={{ ml: 1 }}>months</Typography>,
                  }}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  multiline
                  rows={4}
                  label="Description (Optional)"
                  value={projectDetails.description}
                  onChange={(e) =>
                    setProjectDetails({ ...projectDetails, description: e.target.value })
                  }
                  placeholder="Provide additional project details..."
                />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      )}

      {activeStep === 2 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Review Your Submission
            </Typography>

            {/* Files Review */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                Documents ({files.length})
              </Typography>
              {files.map((file, index) => (
                <Chip
                  key={index}
                  label={file.name}
                  icon={<InsertDriveFile />}
                  sx={{ mr: 1, mb: 1 }}
                />
              ))}
            </Box>

            {/* Project Details Review */}
            <Box>
              <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                Project Information
              </Typography>
              <Grid container spacing={2}>
                {Object.entries(projectDetails).map(
                  ([key, value]) =>
                    value && (
                      <Grid item xs={12} sm={6} key={key}>
                        <Typography variant="caption" color="text.secondary">
                          {key
                            .replace(/([A-Z])/g, ' $1')
                            .replace(/^./, (str) => str.toUpperCase())}
                        </Typography>
                        <Typography variant="body2" fontWeight="medium">
                          {key === 'estimatedCost' ? `₹ ${value}` : value}
                          {key === 'duration' && ' months'}
                        </Typography>
                      </Grid>
                    )
                )}
              </Grid>
            </Box>

            {/* Upload Progress */}
            {uploading && (
              <Box sx={{ mt: 3 }}>
                <Typography variant="body2" gutterBottom>
                  Uploading... {uploadProgress}%
                </Typography>
                <LinearProgress variant="determinate" value={uploadProgress} />
              </Box>
            )}
          </CardContent>
        </Card>
      )}

      {/* Action Buttons */}
      {!success && (
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 3 }}>
          <Button disabled={activeStep === 0 || uploading} onClick={handleBack}>
            Back
          </Button>
          <Box>
            {activeStep < steps.length - 1 ? (
              <Button variant="contained" onClick={handleNext}>
                Next
              </Button>
            ) : (
              <Button
                variant="contained"
                onClick={handleSubmit}
                disabled={uploading}
                startIcon={uploading ? <CircularProgress size={20} /> : <CloudUpload />}
              >
                {uploading ? t('upload.processing') : t('upload.submit')}
              </Button>
            )}
          </Box>
        </Box>
      )}
    </Box>
  )
}

export default Upload