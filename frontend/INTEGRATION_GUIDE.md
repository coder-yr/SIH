# Frontend UI Integration Guide

## Overview

This document describes the comprehensive frontend UI integration with the backend analysis endpoints. The frontend now supports full document analysis with risk assessment, compliance checking, and report generation.

## Architecture

### Services Layer

#### 1. Analysis Service (`services/analysis.service.ts`)
Main service that orchestrates all analysis operations:
- **Risk Analysis**: POST `/api/v1/risk`
- **Compliance Analysis**: POST `/api/v1/compliance`
- **Report Generation**: POST `/api/v1/reports`
- **Comprehensive Analysis**: Runs all analyses in parallel

```typescript
// Usage Example
import { analysisService } from '../services/analysis.service';

const result = await analysisService.performComprehensiveAnalysis(
  documentId,
  documentContent
);
```

#### 2. Risk Service (`services/risk.service.ts`)
Handles risk-specific operations with backward compatibility for legacy APIs.

#### 3. Compliance Service (`services/compliance.service.ts`)
Manages compliance checking with support for both new and legacy formats.

#### 4. Report Service (`services/report.service.ts`)
Generates detailed analysis reports with multiple report types (summary, detailed, executive).

### Components

#### 1. RiskAnalysisCard (`components/RiskAnalysisCard.tsx`)
Displays comprehensive risk analysis results:
- Overall risk score with visual progress bar
- Risk level indicator (Low/Moderate/High/Critical)
- Individual risk factors with weights and scores
- Recommendations

**Props:**
```typescript
interface RiskAnalysisCardProps {
  data: RiskAnalysisResponse;
  loading?: boolean;
}
```

#### 2. ComplianceAnalysisCard (`components/ComplianceAnalysisCard.tsx`)
Shows compliance analysis with:
- Overall compliance score
- Category-wise scores
- Compliance issues with severity levels
- Expandable issue details with recommendations

**Props:**
```typescript
interface ComplianceAnalysisCardProps {
  data: ComplianceAnalysisResponse;
  loading?: boolean;
}
```

#### 3. ReportCard (`components/ReportCard.tsx`)
Renders detailed analysis reports:
- Executive summary
- Key findings
- Detailed sections with subsections
- Download and print functionality

**Props:**
```typescript
interface ReportCardProps {
  data: ReportResponse;
  loading?: boolean;
  onDownload?: () => void;
  onPrint?: () => void;
}
```

### Pages

#### AnalysisPage (`pages/AnalysisPage.tsx`)
Main analysis interface with:
- Tabbed navigation (Risk/Compliance/Report)
- Overall score summary
- Document information
- Real-time analysis status
- Refresh functionality

**Features:**
- Automatic document content fetching
- Parallel analysis execution
- Error handling with retry capability
- Loading states
- Breadcrumb navigation

## API Integration

### Backend Endpoints

All endpoints expect JSON payloads:

#### Risk Analysis
```json
POST /api/v1/risk
{
  "document_id": "string",
  "content": "string"
}
```

**Response:**
```json
{
  "document_id": "string",
  "risk_score": 0.425,
  "risk_level": "Moderate",
  "risk_factors": [
    {
      "category": "string",
      "weight": 0.25,
      "score": 0.6,
      "description": "string"
    }
  ],
  "recommendations": ["string"],
  "analysis_date": "ISO8601"
}
```

#### Compliance Analysis
```json
POST /api/v1/compliance
{
  "document_id": "string",
  "content": "string"
}
```

**Response:**
```json
{
  "document_id": "string",
  "compliance_score": 78.5,
  "overall_status": "Partially Compliant",
  "issues": [
    {
      "category": "string",
      "severity": "high",
      "description": "string",
      "recommendation": "string"
    }
  ],
  "category_scores": {
    "environmental": 85.0,
    "financial": 72.0
  },
  "recommendations": ["string"],
  "analysis_date": "ISO8601"
}
```

#### Report Generation
```json
POST /api/v1/reports
{
  "document_id": "string",
  "content": "string",
  "report_type": "detailed"
}
```

**Response:**
```json
{
  "document_id": "string",
  "report_type": "detailed",
  "generated_date": "ISO8601",
  "summary": "string",
  "sections": [
    {
      "title": "string",
      "content": "string",
      "subsections": []
    }
  ],
  "key_findings": ["string"],
  "recommendations": ["string"],
  "metadata": {
    "page_count": 10,
    "word_count": 5000,
    "analysis_version": "1.0.0"
  }
}
```

## Configuration

### API Base URL
Set in `src/config.ts`:
```typescript
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';
```

### Environment Variables
Create `.env` file:
```
REACT_APP_API_URL=http://localhost:8000/api/v1
```

## Localization

Translations are available in three languages:
- English (`en.json`)
- Hindi (`hi.json`)
- Assamese (`as.json`)

### Key Translation Paths
```
analysis.title
analysis.tabs.risk
analysis.tabs.compliance
analysis.tabs.report
analysis.risk.*
analysis.complianceAnalysis.*
analysis.report.*
```

## Usage Examples

### 1. Navigate to Analysis Page
```typescript
import { useNavigate } from 'react-router-dom';

const navigate = useNavigate();
navigate(`/analysis/${documentId}`);
```

### 2. Perform Analysis Programmatically
```typescript
import { analysisService } from '../services/analysis.service';

const performAnalysis = async (docId: string, content: string) => {
  try {
    const result = await analysisService.performComprehensiveAnalysis(
      docId,
      content
    );
    
    console.log('Risk Score:', result.risk_analysis.risk_score);
    console.log('Compliance Score:', result.compliance_analysis.compliance_score);
    console.log('Overall Score:', result.overall_score);
  } catch (error) {
    console.error('Analysis failed:', error);
  }
};
```

### 3. Use Individual Analysis Services
```typescript
import { RiskService } from '../services/risk.service';

const riskResult = await RiskService.analyzeRisk({
  document_id: 'doc-123',
  content: documentText
});
```

## Styling & Theming

Components use Material-UI (MUI) with custom theme:
- Primary color for main actions
- Success/Warning/Error colors for status indicators
- Consistent spacing and elevation
- Responsive design with Grid layout

## Error Handling

All services implement comprehensive error handling:
```typescript
try {
  const result = await analysisService.performComprehensiveAnalysis(id, content);
  
  if (result.status === 'failed') {
    // Handle complete failure
  } else if (result.status === 'partial') {
    // Handle partial success
  }
} catch (error) {
  // Handle network/API errors
  setError(error.message);
}
```

## Testing

### Test Analysis Endpoint
```bash
# From backend directory
python test_nlp_endpoints.py
```

### Test Frontend
```bash
cd frontend
npm run dev
# Navigate to http://localhost:3000/analysis/{document-id}
```

## Deployment Considerations

1. **API Base URL**: Update `REACT_APP_API_URL` for production
2. **CORS**: Ensure backend allows frontend origin
3. **Authentication**: Add JWT token handling if required
4. **Build**: `npm run build` for production bundle
5. **Environment**: Set proper environment variables

## Future Enhancements

- [ ] Real-time analysis progress updates via WebSocket
- [ ] PDF report export functionality
- [ ] Batch document analysis
- [ ] Analysis history and comparison
- [ ] Custom report templates
- [ ] Advanced filtering and sorting
- [ ] Export to Excel/CSV
- [ ] Email notifications

## Troubleshooting

### Common Issues

**Issue**: API not responding
```typescript
// Check health endpoint
const isHealthy = await analysisService.healthCheck();
```

**Issue**: CORS errors
- Ensure backend has proper CORS configuration
- Check API_BASE_URL matches backend

**Issue**: Document content not loading
- Verify document API endpoint
- Check document ID is valid
- Ensure user has permissions

## Support

For issues or questions:
1. Check console for error messages
2. Verify backend is running: `http://localhost:8000/health`
3. Test endpoints with Postman/curl
4. Review network tab in browser DevTools

## Version History

- **v1.0.0** (2025-10-05): Initial comprehensive UI integration
  - Analysis service with all endpoints
  - Risk, Compliance, and Report components
  - Multilingual support (EN, HI, AS)
  - Comprehensive error handling
