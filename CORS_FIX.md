# 🔧 CORS Error & ML Insights Fix

## Problem 1: CORS Error ✅ FIXED

### Error Message:
```
Access to XMLHttpRequest at 'http://127.0.0.1:8000/api/v1/reports/...' 
from origin 'http://localhost:3000' has been blocked by CORS policy
```

### Solution Applied:
Updated `backend/app/main.py` CORS configuration with:
- Added `max_age=3600` for preflight caching
- Ensured all origins are properly listed
- Already has `allow_methods=["*"]` and `allow_headers=["*"]`

### ✅ Fix Applied - Restart Backend Required

---

## Problem 2: ML Insights Not Showing

### Issue:
ML Insights Card is not appearing in the Risk Analysis tab even though the data might be available.

### Root Cause:
The `RiskAnalysisCard` component expects `nlp_insights` in the response, but we need to verify:
1. Backend is returning `nlp_insights` in the risk prediction response
2. Frontend is properly passing the data to the component

---

## 🔧 Quick Fix Steps

### Step 1: Restart Backend (REQUIRED)
```bash
# Stop current backend (Ctrl+C)
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000
```

### Step 2: Test API Directly
```bash
# Test if ML insights are in the response
curl http://localhost:8000/api/v1/risk/{your-document-id}
```

**Look for:**
```json
{
  "nlp_insights": {
    "ml_model_used": true,
    "ml_predictions": {
      "probs": {...}
    }
  }
}
```

### Step 3: Check Frontend Console
1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for the risk analysis response
4. Check if `nlp_insights` is present

---

## 🐛 Debugging ML Insights

### Check 1: Verify API Response
```javascript
// In browser console after loading analysis page:
// The response should have nlp_insights
```

### Check 2: Verify Component Rendering
The `RiskAnalysisCard` should show ML Insights if:
- `data.nlp_insights` exists
- `data.nlp_insights.ml_model_used === true`

### Check 3: Backend ML Status
```bash
curl http://localhost:8000/api/v1/risk/ml/status
```

Should return:
```json
{
  "status": "available",
  "message": "ML models are loaded and ready"
}
```

---

## 🎯 Most Likely Issues

### Issue 1: Backend Not Restarted
**Solution:** Restart backend to apply CORS changes

### Issue 2: ML Models Not Loaded
**Solution:** 
```bash
cd backend
python test_ml_integration.py
```

### Issue 3: Document Has No Text Content
**Solution:** ML insights only show if document has extracted text

### Issue 4: API Response Missing nlp_insights
**Solution:** Check backend logs for errors during risk prediction

---

## ✅ Verification Checklist

- [ ] Backend restarted with new CORS settings
- [ ] No CORS errors in browser console
- [ ] `/api/v1/risk/ml/status` returns "available"
- [ ] Risk analysis API returns `nlp_insights` object
- [ ] `nlp_insights.ml_model_used` is `true`
- [ ] ML Insights Card appears in UI

---

## 🚀 Quick Test

### 1. Restart Backend
```bash
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Check ML Status
Open: `http://localhost:8000/api/v1/risk/ml/status`

### 3. Test Risk Analysis
Open: `http://localhost:8000/api/v1/risk/{document-id}`

### 4. Refresh Frontend
- Clear browser cache (Ctrl+Shift+R)
- Navigate to analysis page
- Check if ML Insights Card appears

---

## 📊 Expected Result

After fix, you should see:

```
┌─────────────────────────────────────────────────┐
│  Risk Analysis Tab                              │
├──────────────────────┬──────────────────────────┤
│  Risk Analysis Card  │  🧠 ML Insights Card     │
│                      │  [ML Active ✓]           │
│  • Overall: 51.2%    │                          │
│  • Cost: 52%         │  Financial:    ████ 75%  │
│  • Technical: 47%    │  Environmental: ██ 45%   │
│  • Environmental:52% │  Regulatory:   ███ 55%   │
│  • Resource: 47%     │  Schedule:     ███ 60%   │
│  • Regulatory: 57%   │                          │
│                      │  ✓ Mitigation: 65%       │
│  • Recommendations   │  ML Score: 58%           │
└──────────────────────┴──────────────────────────┘
```

---

## 🔍 Still Not Working?

### Debug Steps:

1. **Check Backend Logs**
   - Look for "✅ ML predictions applied"
   - Look for any errors during risk prediction

2. **Check Frontend Network Tab**
   - Open DevTools → Network
   - Find the risk analysis request
   - Check the response JSON
   - Verify `nlp_insights` is present

3. **Check Component Props**
   - Add console.log in `RiskAnalysisCard.tsx`:
   ```tsx
   console.log('Risk data:', data);
   console.log('NLP Insights:', data.nlp_insights);
   ```

4. **Verify ML Service**
   ```bash
   cd backend
   python test_ml_integration.py
   ```

---

## 💡 Common Solutions

### Solution 1: Clear Everything
```bash
# Stop all servers
# Clear browser cache
# Restart backend
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000

# Restart frontend
cd d:\yash\SIH\25185\frontend
npm run dev
```

### Solution 2: Force ML Service Reload
```bash
# In backend, add this to main.py startup:
from ml.inference.ml_service import get_ml_service
ml_service = get_ml_service()
print(f"ML Service Status: {ml_service.get_model_info()}")
```

### Solution 3: Check Document Has Text
```bash
# Verify document has extracted text
curl http://localhost:8000/api/v1/dpr/documents/{document-id}
# Look for: extracted_info.text
```

---

## 🎉 Success Indicators

You'll know it's working when:
1. ✅ No CORS errors in console
2. ✅ Green "ML Active" badge in navbar
3. ✅ ML Insights Card appears next to Risk Analysis
4. ✅ Shows probability scores for each risk category
5. ✅ Shows mitigation detection
6. ✅ Shows overall ML score

---

**Next Step: Restart your backend server and test!**
