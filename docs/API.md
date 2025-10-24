# API Documentation - DPR Assessment System

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

### POST /auth/login
Login with email and password to get JWT token.

**Request Body:**
```json
{
  "email": "user@mdoner.gov.in",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "64f7b1a2c9d8e1f2a3b4c5d6",
    "email": "user@mdoner.gov.in",
    "full_name": "John Doe",
    "role": "analyst"
  }
}
```

### POST /auth/register
Register a new user (admin only).

**Request Body:**
```json
{
  "email": "newuser@mdoner.gov.in",
  "username": "newuser",
  "full_name": "New User",
  "password": "securepassword",
  "department": "Planning",
  "role": "user"
}
```

## DPR Management

### POST /dpr/upload
Upload a new DPR document for analysis.

**Headers:**
```
Authorization: Bearer <jwt_token>
Content-Type: multipart/form-data
```

**Form Data:**
```
file: <PDF/DOC file>
title: "Project Title"
description: "Project description"
project_type: "road"
state: "Assam"
district: "Guwahati"
estimated_cost: 50000000
project_duration: 24
priority: "high"
```

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5d7",
  "title": "NH-27 Road Construction",
  "file_name": "dpr_document.pdf",
  "status": "uploaded",
  "message": "Document uploaded successfully. Analysis will begin shortly."
}
```

### GET /dpr/documents
Get list of DPR documents with pagination.

**Query Parameters:**
- `skip`: Number of documents to skip (default: 0)
- `limit`: Number of documents to return (default: 50)
- `status`: Filter by status (optional)
- `project_type`: Filter by project type (optional)

**Response:**
```json
{
  "documents": [
    {
      "id": "64f7b1a2c9d8e1f2a3b4c5d7",
      "title": "NH-27 Road Construction",
      "project_type": "road",
      "state": "Assam",
      "status": "analyzed",
      "priority": "high",
      "estimated_cost": 50000000,
      "created_at": "2023-09-06T10:30:00Z",
      "analysis_score": 85.5
    }
  ],
  "total": 25,
  "skip": 0,
  "limit": 50
}
```

### GET /dpr/documents/{document_id}
Get detailed information about a specific DPR document.

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5d7",
  "title": "NH-27 Road Construction",
  "description": "Construction of 45km road connecting...",
  "file_name": "nh27_dpr.pdf",
  "file_size": 15728640,
  "project_type": "road",
  "state": "Assam",
  "district": "Guwahati",
  "estimated_cost": 50000000,
  "project_duration": 24,
  "status": "analyzed",
  "priority": "high",
  "uploaded_by": "64f7b1a2c9d8e1f2a3b4c5d6",
  "created_at": "2023-09-06T10:30:00Z",
  "updated_at": "2023-09-06T12:45:00Z"
}
```

## Analysis Results

### GET /analysis/{document_id}
Get complete analysis results for a DPR document.

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5d8",
  "document_id": "64f7b1a2c9d8e1f2a3b4c5d7",
  "completeness_score": 85.0,
  "technical_feasibility_score": 78.5,
  "compliance_score": 92.0,
  "overall_score": 85.2,
  "missing_sections": [
    "Environmental Impact Assessment",
    "Traffic Impact Study"
  ],
  "inconsistencies": [
    {
      "type": "budget_mismatch",
      "description": "Total project cost doesn't match sum of components",
      "severity": "high",
      "location": "Budget Section 4.2"
    }
  ],
  "recommendations": [
    "Complete Environmental Impact Assessment",
    "Provide detailed traffic study",
    "Reconcile budget calculations"
  ],
  "extracted_data": {
    "project_cost": 50000000,
    "timeline": "24 months",
    "contractor": "ABC Construction Ltd",
    "location": "Guwahati, Assam"
  },
  "processing_time": 125.5,
  "ai_models_used": ["bert-base-uncased", "custom-dpr-classifier"],
  "created_at": "2023-09-06T12:45:00Z"
}
```

### POST /analysis/reanalyze/{document_id}
Trigger re-analysis of a DPR document.

**Response:**
```json
{
  "message": "Re-analysis initiated",
  "task_id": "64f7b1a2c9d8e1f2a3b4c5d9",
  "estimated_completion": "2023-09-06T13:15:00Z"
}
```

## Risk Assessment

### GET /risk/{document_id}
Get risk assessment results for a DPR document.

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5da",
  "document_id": "64f7b1a2c9d8e1f2a3b4c5d7",
  "cost_overrun_risk": 65.0,
  "timeline_delay_risk": 70.0,
  "environmental_risk": 45.0,
  "resource_shortage_risk": 55.0,
  "technical_risk": 40.0,
  "overall_risk_score": 55.0,
  "risk_category": "medium",
  "risk_factors": {
    "cost_factors": [
      "Historical cost overruns in similar projects",
      "Inflation rate uncertainty"
    ],
    "timeline_factors": [
      "Monsoon season delays",
      "Land acquisition challenges"
    ],
    "environmental_factors": [
      "Forest clearance required",
      "Wildlife corridor impact"
    ]
  },
  "mitigation_strategies": [
    "Implement robust cost monitoring",
    "Plan for monsoon delays",
    "Early engagement with forest department"
  ],
  "similar_projects": [
    {
      "name": "NH-15 Extension",
      "location": "Meghalaya",
      "cost_variance": 15.5,
      "timeline_variance": 8.2
    }
  ],
  "predicted_cost_variance": 12.5,
  "predicted_timeline_variance": 6.8,
  "created_at": "2023-09-06T12:50:00Z"
}
```

## Compliance Checking

### GET /compliance/{document_id}
Get compliance check results for a DPR document.

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5db",
  "document_id": "64f7b1a2c9d8e1f2a3b4c5d7",
  "guideline_compliance_score": 88.0,
  "regulatory_compliance_score": 82.0,
  "environmental_compliance_score": 75.0,
  "financial_compliance_score": 90.0,
  "overall_compliance_score": 83.8,
  "compliance_status": "partial",
  "passed_checks": [
    {
      "check_id": "MDoNER_001",
      "description": "Project justification provided",
      "category": "guideline"
    },
    {
      "check_id": "FIN_003",
      "description": "Budget breakdown detailed",
      "category": "financial"
    }
  ],
  "failed_checks": [
    {
      "check_id": "ENV_002",
      "description": "Environmental clearance certificate missing",
      "category": "environmental",
      "severity": "high"
    }
  ],
  "warnings": [
    {
      "check_id": "REG_005",
      "description": "Land acquisition plan incomplete",
      "category": "regulatory",
      "severity": "medium"
    }
  ],
  "created_at": "2023-09-06T12:55:00Z"
}
```

## Reports

### GET /reports/summary
Get system-wide summary report.

**Query Parameters:**
- `start_date`: Start date for report (ISO format)
- `end_date`: End date for report (ISO format)
- `state`: Filter by state (optional)
- `project_type`: Filter by project type (optional)

**Response:**
```json
{
  "report_period": {
    "start_date": "2023-09-01T00:00:00Z",
    "end_date": "2023-09-30T23:59:59Z"
  },
  "total_documents": 150,
  "documents_by_status": {
    "uploaded": 25,
    "processing": 10,
    "analyzed": 115
  },
  "average_scores": {
    "completeness": 82.5,
    "technical_feasibility": 78.2,
    "compliance": 85.1,
    "overall": 81.9
  },
  "risk_distribution": {
    "low": 45,
    "medium": 75,
    "high": 25,
    "critical": 5
  },
  "top_issues": [
    {
      "issue": "Environmental clearance missing",
      "count": 35,
      "percentage": 23.3
    },
    {
      "issue": "Budget inconsistencies",
      "count": 28,
      "percentage": 18.7
    }
  ],
  "state_wise_summary": {
    "Assam": {
      "documents": 45,
      "average_score": 84.2
    },
    "Arunachal Pradesh": {
      "documents": 25,
      "average_score": 79.8
    }
  }
}
```

### GET /reports/export/{document_id}
Export detailed analysis report for a document.

**Query Parameters:**
- `format`: Export format (pdf, docx, json)
- `sections`: Comma-separated list of sections to include

**Response:**
Binary file download or JSON data depending on format.

## User Management

### GET /users/profile
Get current user profile information.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "id": "64f7b1a2c9d8e1f2a3b4c5d6",
  "email": "analyst@mdoner.gov.in",
  "username": "analyst1",
  "full_name": "Jane Analyst",
  "department": "Planning Division",
  "role": "analyst",
  "is_active": true,
  "created_at": "2023-08-15T09:00:00Z",
  "last_login": "2023-09-06T08:30:00Z"
}
```

### PUT /users/profile
Update current user profile.

**Request Body:**
```json
{
  "full_name": "Jane Smith Analyst",
  "department": "Technical Division"
}
```

### GET /users (Admin only)
Get list of all users with pagination.

**Query Parameters:**
- `skip`: Number of users to skip (default: 0)
- `limit`: Number of users to return (default: 50)
- `role`: Filter by role (optional)
- `is_active`: Filter by active status (optional)

## Error Responses

All API endpoints return consistent error responses:

### 400 Bad Request
```json
{
  "error": "validation_error",
  "message": "Invalid input data",
  "details": {
    "field": "email",
    "issue": "Invalid email format"
  }
}
```

### 401 Unauthorized
```json
{
  "error": "authentication_required",
  "message": "Valid authentication token required"
}
```

### 403 Forbidden
```json
{
  "error": "insufficient_permissions",
  "message": "User does not have required permissions for this action"
}
```

### 404 Not Found
```json
{
  "error": "resource_not_found",
  "message": "The requested document was not found"
}
```

### 422 Unprocessable Entity
```json
{
  "error": "validation_error",
  "message": "Request validation failed",
  "details": [
    {
      "field": "estimated_cost",
      "message": "Must be a positive number"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "error": "internal_server_error",
  "message": "An unexpected error occurred",
  "request_id": "req_64f7b1a2c9d8e1f2"
}
```

## Rate Limits

- General API endpoints: 100 requests per minute
- Authentication endpoints: 5 requests per minute
- File upload endpoints: 10 requests per minute
- Export/download endpoints: 20 requests per minute

## SDK Usage Examples

### Python SDK
```python
import requests
import json

# Login
login_response = requests.post(
    'http://localhost:8000/api/v1/auth/login',
    json={'email': 'user@mdoner.gov.in', 'password': 'password'}
)
token = login_response.json()['access_token']

# Upload DPR
headers = {'Authorization': f'Bearer {token}'}
files = {'file': open('dpr.pdf', 'rb')}
data = {
    'title': 'Sample Project',
    'project_type': 'road',
    'state': 'Assam'
}

upload_response = requests.post(
    'http://localhost:8000/api/v1/dpr/upload',
    headers=headers,
    files=files,
    data=data
)
```

### JavaScript SDK
```javascript
// Login
const loginResponse = await fetch('http://localhost:8000/api/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@mdoner.gov.in',
    password: 'password'
  })
});

const { access_token } = await loginResponse.json();

// Get documents
const documentsResponse = await fetch('http://localhost:8000/api/v1/dpr/documents', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});

const documents = await documentsResponse.json();
```