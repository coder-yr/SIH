# Quick Start Guide - DPR Analysis System

## Prerequisites
- Node.js (v16 or higher)
- Python 3.9+
- MongoDB (running)
- Backend server running on port 8000

## Setup Instructions

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install dependencies (if not already done)
pip install -r requirements.txt

# Start the backend server
uvicorn app.main:app --reload --port 8000
```

Backend should be running at: `http://localhost:8000`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

Frontend should be running at: `http://localhost:3000` (or the port shown in console)

## Testing the Integration

### Option 1: Use the Test Page

1. Open browser and navigate to: `http://localhost:3000/analysis-test`
2. Enter a document ID (e.g., `test-doc-001`)
3. Enter or paste document content
4. Click "Run All Analyses" to test all endpoints at once
5. Or click individual buttons to test specific analyses

### Option 2: Use the Main Analysis Page

1. Navigate to: `http://localhost:3000/analysis/{document-id}`
2. Replace `{document-id}` with an actual document ID from your database
3. The page will automatically fetch the document and run analysis

### Option 3: Test Backend Directly

```bash
# From backend directory
python test_nlp_endpoints.py
```

## Sample Document Content for Testing

```text
This is a sample DPR document for road construction project in Assam.

Project Details:
- Project Type: Road Construction
- Location: Guwahati to Dispur
- Length: 50 km
- Estimated Cost: Rs. 100 Crores
- Duration: 24 months

Environmental Impact:
- Forest clearance required
- Wildlife corridor consideration needed
- Water body impact assessment completed

Financial Details:
- Budget allocation: Rs. 100 Crores
- Funding source: Central Government
- State contribution: Rs. 20 Crores

Technical Specifications:
- Road width: 12 meters
- Number of lanes: 4
- Bridge construction: 2 bridges
- Tunnel construction: None

Compliance Status:
- Environmental clearance: Pending
- Forest clearance: Approved
- CRZ clearance: Not applicable
- Heritage clearance: Not required

Risk Factors:
- Monsoon impact on construction
- Land acquisition challenges
- Resource availability concerns
- Technical complexity: Medium
```

## Verification Steps

### 1. Check Backend Health
```bash
curl http://localhost:8000/health
```
Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### 2. Test Risk Analysis Endpoint
```bash
curl -X POST http://localhost:8000/api/v1/risk \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "test-001",
    "content": "Sample DPR content here..."
  }'
```

### 3. Test Compliance Endpoint
```bash
curl -X POST http://localhost:8000/api/v1/compliance \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "test-001",
    "content": "Sample DPR content here..."
  }'
```

### 4. Test Reports Endpoint
```bash
curl -X POST http://localhost:8000/api/v1/reports \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "test-001",
    "content": "Sample DPR content here..."
  }'
```

## Expected Results

### Risk Analysis Response
- Risk score (0-1 scale)
- Risk level (Low/Moderate/High/Critical)
- Risk factors with weights and scores
- Recommendations

### Compliance Analysis Response
- Compliance score (0-100%)
- Overall status
- Category-wise scores
- Issues with severity levels
- Recommendations

### Report Response
- Executive summary
- Detailed sections
- Key findings
- Recommendations
- Metadata

## Troubleshooting

### Backend Not Starting
```bash
# Check if port 8000 is available
netstat -ano | findstr :8000

# If port is in use, kill the process or use a different port
uvicorn app.main:app --reload --port 8001
# Update frontend config.ts accordingly
```

### Frontend Not Connecting to Backend
1. Check `frontend/src/config.ts` - API_BASE_URL should match backend port
2. Check browser console for CORS errors
3. Verify backend CORS configuration allows frontend origin

### MongoDB Connection Issues
```bash
# Check if MongoDB is running
mongosh

# If not running, start MongoDB service
net start MongoDB  # Windows
# or
sudo systemctl start mongod  # Linux
```

### Analysis Returning Errors
1. Check backend logs for detailed error messages
2. Verify document content is not empty
3. Ensure all required fields are present
4. Check NLP service is properly configured

## Development Tips

### Hot Reload
Both frontend and backend support hot reload:
- Frontend: Changes to .tsx/.ts files auto-reload
- Backend: Changes to .py files auto-reload (with --reload flag)

### API Documentation
Access interactive API docs:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Browser DevTools
- Network tab: Monitor API calls
- Console tab: Check for errors
- React DevTools: Inspect component state

### State Management
Frontend uses Redux for state management. Check Redux DevTools for:
- Current state
- Action history
- Time travel debugging

## Environment Configuration

### Frontend .env
```env
REACT_APP_API_URL=http://localhost:8000/api/v1
REACT_APP_ENV=development
```

### Backend .env
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=dpr_analysis
SECRET_KEY=your-secret-key-here
```

## Next Steps

1. **Explore UI**: Navigate through all analysis tabs
2. **Test Different Documents**: Try various document types and sizes
3. **Check Translations**: Switch languages (EN/HI/AS)
4. **Monitor Performance**: Check response times and resource usage
5. **Review Logs**: Check both frontend console and backend logs

## Production Deployment

### Frontend Build
```bash
cd frontend
npm run build
# Deploy contents of build/ directory
```

### Backend Deployment
```bash
cd backend
# Use gunicorn or uvicorn with proper workers
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Environment Variables
Set proper production values:
- API URLs
- Database connections
- Secret keys
- CORS origins

## Support

For issues or questions:
1. Check INTEGRATION_GUIDE.md
2. Review backend/frontend logs
3. Test endpoints individually
4. Check network connectivity

## Success Indicators

✅ Backend health check passes  
✅ Frontend loads without errors  
✅ API calls return 200 status  
✅ Analysis results display correctly  
✅ All three analysis types work  
✅ Language switching functions  
✅ Error handling works properly  

---
**Ready to go!** Your DPR Analysis System is now fully integrated and operational.
