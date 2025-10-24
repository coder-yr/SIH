import React, { useState, useEffect } from 'react'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  TextField,
  Grid,
  Chip,
  Avatar,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  IconButton,
  Menu,
  MenuItem,
  InputAdornment,
  Select,
  FormControl,
  InputLabel,
  Paper,
  Tooltip,
  useTheme,
} from '@mui/material'
import { useTranslation } from 'react-i18next'
import { useNavigate, useSearchParams } from 'react-router-dom'
import {
  Search,
  FilterList,
  Download,
  MoreVert,
  Visibility,
  Edit,
  Delete,
  FileDownload,
  Assessment,
  CheckCircle,
  Warning,
  Error as ErrorIcon,
  Schedule,
} from '@mui/icons-material'
import { ReportService } from '../services/report.service'

interface ReportData {
  id: string
  title: string
  projectType: string
  status: 'analyzed' | 'processing' | 'error' | 'pending'
  score: number | null
  riskLevel: 'low' | 'moderate' | 'high' | null
  uploadDate: string
  state: string
  cost: string
}

const Reports = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const theme = useTheme()
  const [searchParams, setSearchParams] = useSearchParams()

  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(10)
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [riskFilter, setRiskFilter] = useState<string>('all')
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null)
  const [selectedReport, setSelectedReport] = useState<string | null>(null)

  // Sample data - replace with API call
  const [reports, setReports] = useState<ReportData[]>([
    {
      id: 'doc-001',
      title: 'Road Construction Project - NH47',
      projectType: 'Road Construction',
      status: 'analyzed',
      score: 87,
      riskLevel: 'low',
      uploadDate: '2025-10-03',
      state: 'Assam',
      cost: '₹ 50 Cr',
    },
    {
      id: 'doc-002',
      title: 'Bridge Development - Brahmaputra',
      projectType: 'Bridge Development',
      status: 'processing',
      score: null,
      riskLevel: null,
      uploadDate: '2025-10-04',
      state: 'Assam',
      cost: '₹ 120 Cr',
    },
    {
      id: 'doc-003',
      title: 'Water Supply System - Guwahati',
      projectType: 'Water Supply',
      status: 'analyzed',
      score: 72,
      riskLevel: 'moderate',
      uploadDate: '2025-10-02',
      state: 'Assam',
      cost: '₹ 35 Cr',
    },
    {
      id: 'doc-004',
      title: 'Airport Expansion - Lokpriya Gopinath',
      projectType: 'Infrastructure',
      status: 'analyzed',
      score: 65,
      riskLevel: 'high',
      uploadDate: '2025-10-01',
      state: 'Assam',
      cost: '₹ 200 Cr',
    },
    {
      id: 'doc-005',
      title: 'Healthcare Facility - District Hospital',
      projectType: 'Healthcare Facility',
      status: 'analyzed',
      score: 91,
      riskLevel: 'low',
      uploadDate: '2025-09-30',
      state: 'Meghalaya',
      cost: '₹ 45 Cr',
    },
  ])

  useEffect(() => {
    // Check URL params for filters
    const filterParam = searchParams.get('filter')
    if (filterParam === 'high-risk') {
      setRiskFilter('high')
    }
  }, [searchParams])

  const getStatusInfo = (status: string) => {
    switch (status) {
      case 'analyzed':
        return {
          label: 'Analyzed',
          color: theme.palette.success.main,
          icon: <CheckCircle fontSize="small" />,
        }
      case 'processing':
        return {
          label: 'Processing',
          color: theme.palette.info.main,
          icon: <Schedule fontSize="small" />,
        }
      case 'error':
        return {
          label: 'Error',
          color: theme.palette.error.main,
          icon: <ErrorIcon fontSize="small" />,
        }
      default:
        return {
          label: 'Pending',
          color: theme.palette.warning.main,
          icon: <Warning fontSize="small" />,
        }
    }
  }

  const getRiskInfo = (risk: string | null) => {
    if (!risk) return null
    switch (risk) {
      case 'low':
        return { label: 'Low', color: theme.palette.success.main }
      case 'moderate':
        return { label: 'Moderate', color: theme.palette.warning.main }
      case 'high':
        return { label: 'High', color: theme.palette.error.main }
      default:
        return null
    }
  }

  const filteredReports = reports.filter((report) => {
    const matchesSearch =
      report.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      report.projectType.toLowerCase().includes(searchQuery.toLowerCase()) ||
      report.state.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesStatus = statusFilter === 'all' || report.status === statusFilter
    const matchesRisk =
      riskFilter === 'all' ||
      report.riskLevel === riskFilter ||
      (riskFilter === 'none' && !report.riskLevel)

    return matchesSearch && matchesStatus && matchesRisk
  })

  const handleMenuOpen = (event: React.MouseEvent<HTMLElement>, reportId: string) => {
    setAnchorEl(event.currentTarget)
    setSelectedReport(reportId)
  }

  const handleMenuClose = () => {
    setAnchorEl(null)
    setSelectedReport(null)
  }

  const handleView = (id: string) => {
    navigate(`/analysis/${id}`)
    handleMenuClose()
  }

  const handleDownload = (id: string) => {
    // Export printable HTML from backend and open in new tab
    ReportService.exportReportHtml({
      document_id: id,
      content: `Report export for ${id}`,
      report_type: 'detailed',
    })
      .then((html) => {
        const blob = new Blob([html], { type: 'text/html' })
        const url = URL.createObjectURL(blob)
        window.open(url, '_blank')
      })
      .catch((e) => console.error('Export failed:', e))
    handleMenuClose()
  }

  const handleDelete = (id: string) => {
    console.log('Delete report:', id)
    // Implement delete functionality
    setReports(reports.filter((r) => r.id !== id))
    handleMenuClose()
  }

  const handleExportAll = () => {
    // For now, just export the first filtered report as a demo
    const first = filteredReports[0]
    if (!first) return
    handleDownload(first.id)
  }

  return (
    <Box sx={{ p: { xs: 2, sm: 3 }, width: '100%' }}>
      {/* Header */}
      <Box mb={3}>
        <Typography
          variant="h4"
          component="h1"
          fontWeight="bold"
          gutterBottom
          sx={{ fontSize: { xs: '1.5rem', sm: '2rem', md: '2.125rem' } }}
        >
          {t('navigation.reports')}
        </Typography>
        <Typography variant="body1" color="text.secondary">
          View and manage all DPR analysis reports
        </Typography>
      </Box>

      {/* Filters and Search */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search reports..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <Search />
                    </InputAdornment>
                  ),
                }}
              />
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>Status</InputLabel>
                <Select
                  value={statusFilter}
                  label="Status"
                  onChange={(e) => setStatusFilter(e.target.value)}
                >
                  <MenuItem value="all">All Status</MenuItem>
                  <MenuItem value="analyzed">Analyzed</MenuItem>
                  <MenuItem value="processing">Processing</MenuItem>
                  <MenuItem value="error">Error</MenuItem>
                  <MenuItem value="pending">Pending</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <FormControl fullWidth size="small">
                <InputLabel>Risk Level</InputLabel>
                <Select
                  value={riskFilter}
                  label="Risk Level"
                  onChange={(e) => setRiskFilter(e.target.value)}
                >
                  <MenuItem value="all">All Risks</MenuItem>
                  <MenuItem value="low">Low Risk</MenuItem>
                  <MenuItem value="moderate">Moderate Risk</MenuItem>
                  <MenuItem value="high">High Risk</MenuItem>
                  <MenuItem value="none">Not Assessed</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<FileDownload />}
                onClick={handleExportAll}
              >
                Export
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Summary Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" fontWeight="bold" color="primary.main">
              {reports.length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Total Reports
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" fontWeight="bold" color="success.main">
              {reports.filter((r) => r.status === 'analyzed').length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Analyzed
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" fontWeight="bold" color="warning.main">
              {reports.filter((r) => r.status === 'processing').length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Processing
            </Typography>
          </Paper>
        </Grid>
        <Grid item xs={6} sm={3}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h4" fontWeight="bold" color="error.main">
              {reports.filter((r) => r.riskLevel === 'high').length}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              High Risk
            </Typography>
          </Paper>
        </Grid>
      </Grid>

      {/* Reports Table */}
      <Card>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Project</TableCell>
                <TableCell>Type</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="center">Score</TableCell>
                <TableCell>Risk</TableCell>
                <TableCell>State</TableCell>
                <TableCell>Cost</TableCell>
                <TableCell>Date</TableCell>
                <TableCell align="center">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredReports
                .slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)
                .map((report) => {
                  const statusInfo = getStatusInfo(report.status)
                  const riskInfo = getRiskInfo(report.riskLevel)
                  return (
                    <TableRow key={report.id} hover>
                      <TableCell>
                        <Typography variant="body2" fontWeight="medium">
                          {report.title}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip label={report.projectType} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>
                        <Chip
                          icon={statusInfo.icon}
                          label={statusInfo.label}
                          size="small"
                          sx={{
                            bgcolor: `${statusInfo.color}20`,
                            color: statusInfo.color,
                            fontWeight: 'medium',
                          }}
                        />
                      </TableCell>
                      <TableCell align="center">
                        {report.score ? (
                          <Typography
                            variant="body2"
                            fontWeight="bold"
                            sx={{
                              color:
                                report.score >= 80
                                  ? 'success.main'
                                  : report.score >= 60
                                  ? 'warning.main'
                                  : 'error.main',
                            }}
                          >
                            {report.score}%
                          </Typography>
                        ) : (
                          <Typography variant="body2" color="text.secondary">
                            -
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>
                        {riskInfo ? (
                          <Chip
                            label={riskInfo.label}
                            size="small"
                            sx={{
                              bgcolor: `${riskInfo.color}20`,
                              color: riskInfo.color,
                              fontWeight: 'medium',
                            }}
                          />
                        ) : (
                          <Typography variant="body2" color="text.secondary">
                            N/A
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>{report.state}</TableCell>
                      <TableCell>{report.cost}</TableCell>
                      <TableCell>
                        {new Date(report.uploadDate).toLocaleDateString()}
                      </TableCell>
                      <TableCell align="center">
                        <IconButton
                          size="small"
                          onClick={(e) => handleMenuOpen(e, report.id)}
                        >
                          <MoreVert />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  )
                })}
            </TableBody>
          </Table>
        </TableContainer>
        <TablePagination
          rowsPerPageOptions={[5, 10, 25, 50]}
          component="div"
          count={filteredReports.length}
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={(_, newPage) => setPage(newPage)}
          onRowsPerPageChange={(e) => {
            setRowsPerPage(parseInt(e.target.value, 10))
            setPage(0)
          }}
        />
      </Card>

      {/* Action Menu */}
      <Menu anchorEl={anchorEl} open={Boolean(anchorEl)} onClose={handleMenuClose}>
        <MenuItem onClick={() => selectedReport && handleView(selectedReport)}>
          <Visibility fontSize="small" sx={{ mr: 1 }} />
          View Analysis
        </MenuItem>
        <MenuItem onClick={() => selectedReport && handleDownload(selectedReport)}>
          <Download fontSize="small" sx={{ mr: 1 }} />
          Download Report
        </MenuItem>
        <MenuItem onClick={() => selectedReport && handleDelete(selectedReport)}>
          <Delete fontSize="small" sx={{ mr: 1 }} color="error" />
          Delete
        </MenuItem>
      </Menu>
    </Box>
  )
}

export default Reports