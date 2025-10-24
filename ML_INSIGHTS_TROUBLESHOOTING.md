# 🔍 ML Insights Not Showing - Troubleshooting Guide

## Issue
ML Insights Card is not appearing in the Risk Analysis tab.

---

## ✅ Step-by-Step Fix

### Step 1: Restart Backend (CRITICAL)
```bash
# Stop current backend (Ctrl+C if running)
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000
```

**Why:** CORS settings were updated and require restart.

---

### Step 2: Check ML Service Status

Open in browser:
```
http://localhost:8000/api/v1/risk/ml/status
```

**Expected Response:**
```json
{
  "status": "available",
  "message": "ML models are loaded and ready",
  "details": {
    "basic_model_loaded": true,
    "enhanced_model_loaded": true,
    "available": true
  }
}
```

**If status is "unavailable":**
```bash
cd d:\yash\SIH\25185\backend
python test_ml_integration.py
```

---

### Step 3: Test Risk Analysis API

Replace `{document-id}` with your actual document ID:
```
http://localhost:8000/api/v1/risk/{document-id}
```

**Check Response for:**
```json
{
  "document_id": "...",
  "risk_score": 0.512,
  "risk_level": "Moderate Risk",
  "risk_factors": [...],
  "recommendations": [...],
  "nlp_insights": {              ← MUST BE PRESENT
    "ml_model_used": true,       ← MUST BE TRUE
    "ml_predictions": {
      "probs": {
        "financial": 0.75,
        "environmental": 0.45,
        "regulatory": 0.55,
        "schedule": 0.60
      },
      "mitigation_prob": 0.65,
      "overall_score": 0.58
    }
  }
}
```

---

### Step 4: Check Frontend Console

1. Open your app: `http://localhost:3000`
2. Press `F12` to open DevTools
3. Go to **Console** tab
4. Navigate to Risk Analysis page
5. Look for these debug messages:

```
🔍 RiskAnalysisCard - Full data: {document_id: "...", ...}
🔍 RiskAnalysisCard - NLP Insights: {ml_model_used: true, ...}
🔍 RiskAnalysisCard - ML Model Used: true
```

---

### Step 5: Check Network Tab

1. Open DevTools (`F12`)
2. Go to **Network** tab
3. Navigate to Risk Analysis page
4. Find the request to `/api/v1/risk/{id}`
5. Click on it
6. Go to **Response** tab
7. Verify `nlp_insights` is present

---

## 🐛 Common Issues & Solutions

### Issue 1: CORS Error
**Symptom:** Red errors in console about CORS policy

**Solution:**
```bash
# Restart backend (Step 1 above)
# Clear browser cache: Ctrl+Shift+R
```

---

### Issue 2: ML Service Unavailable
**Symptom:** `/risk/ml/status` returns "unavailable"

**Solution:**
```bash
cd d:\yash\SIH\25185\backend
python test_ml_integration.py
```

**If test fails:**
- Check if `ai_models/risk_models/` directory exists
- Check if 6 `.joblib` files are present
- Check backend console for ML loading errors

---

### Issue 3: nlp_insights is null/undefined
**Symptom:** Console shows `nlp_insights: null` or `undefined`

**Possible Causes:**
1. Document has no extracted text
2. ML service failed silently
3. Backend error during prediction

**Solution:**
```bash
# Check backend logs for errors
# Look for "⚠️ ML prediction error" messages

# Check document has text:
curl http://localhost:8000/api/v1/dpr/documents/{document-id}
# Look for: extracted_info.text
```

---

### Issue 4: ml_model_used is false
**Symptom:** `nlp_insights.ml_model_used: false`

**Cause:** ML models failed to load or predict

**Solution:**
```bash
# Check backend logs for:
"⚠️ ML Service not available"
"⚠️ ML prediction error: ..."

# Verify ML service:
cd backend
python -c "from ml.inference.ml_service import get_ml_service; print(get_ml_service().get_model_info())"
```

---

### Issue 5: Component Not Rendering
**Symptom:** Console shows data is correct but card doesn't appear

**Solution:**
```bash
# Check browser console for React errors
# Try hard refresh: Ctrl+Shift+R
# Check if MLInsightsCard.tsx exists
```

---

## 📋 Complete Checklist

Run through this checklist:

- [ ] Backend restarted after CORS fix
- [ ] No CORS errors in browser console
- [ ] `/risk/ml/status` returns "available"
- [ ] Risk API response includes `nlp_insights`
- [ ] `nlp_insights.ml_model_used` is `true`
- [ ] `nlp_insights.ml_predictions` has data
- [ ] Console shows debug logs from RiskAnalysisCard
- [ ] No React errors in console
- [ ] Browser cache cleared (Ctrl+Shift+R)

---

## 🎯 Quick Debug Commands

### Backend Check
```bash
# 1. Check ML status
curl http://localhost:8000/api/v1/risk/ml/status

# 2. Test ML integration
cd backend && python test_ml_integration.py

# 3. Check risk prediction
curl http://localhost:8000/api/v1/risk/{your-document-id}
```

### Frontend Check
```javascript
// In browser console:
// 1. Check if component exists
console.log(document.querySelector('[class*="MLInsights"]'));

// 2. Check React DevTools
// Install React DevTools extension
// Look for MLInsightsCard component
```

---

## 🔧 Manual Fix

If still not working, try this manual fix:

### 1. Add Console Log to Backend
Edit `backend/app/api/v1/endpoints/risk_prediction.py`:

```python
# After line 254 (ML predictions applied)
print(f"✅ ML predictions applied for document {document_id}")
print(f"📊 ML Predictions: {ml_pred}")
print(f"📊 NLP Insights: {nlp_insights}")
```

### 2. Add Console Log to Frontend
Edit `frontend/src/pages/AnalysisPage.tsx`:

```typescript
// In performAnalysis function, after line 159:
console.log('📊 Analysis Result:', result);
console.log('📊 Risk Analysis:', result.risk_analysis);
console.log('📊 NLP Insights:', result.risk_analysis?.nlp_insights);
```

### 3. Force Component Render
Edit `frontend/src/components/RiskAnalysisCard.tsx`:

```typescript
// After line 86, add:
console.log('🎨 Rendering ML Insights Card:', !!data.nlp_insights);
```

---

## 💡 Expected Behavior

### When Working Correctly:

1. **Backend Logs:**
```
✅ ML predictions applied for document 68ee8cbb552295fb80562d46
📊 ML Predictions: {'probs': {...}, 'mitigation_prob': 0.65}
```

2. **Frontend Console:**
```
🔍 RiskAnalysisCard - Full data: {document_id: "...", nlp_insights: {...}}
🔍 RiskAnalysisCard - NLP Insights: {ml_model_used: true, ...}
🔍 RiskAnalysisCard - ML Model Used: true
```

3. **UI:**
```
┌──────────────────────┬──────────────────────────┐
│  Risk Analysis Card  │  🧠 ML Insights Card     │
│                      │  [ML Active ✓]           │
│  • Overall: 51.2%    │                          │
│  • Risk Factors      │  Financial:    ████ 75%  │
│  • Recommendations   │  Environmental: ██ 45%   │
│                      │  Regulatory:   ███ 55%   │
│                      │  Schedule:     ███ 60%   │
│                      │                          │
│                      │  ✓ Mitigation: 65%       │
│                      │  ML Score: 58%           │
└──────────────────────┴──────────────────────────┘
```

---

## 🚨 Still Not Working?

### Last Resort Steps:

1. **Complete Restart:**
```bash
# Stop everything
# Close all terminals
# Close browser

# Start fresh
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000

# New terminal
cd d:\yash\SIH\25185\frontend
npm run dev

# Open browser in incognito mode
http://localhost:3000
```

2. **Check File Exists:**
```bash
# Verify ML components exist
ls frontend/src/components/MLInsightsCard.tsx
ls backend/ml/inference/ml_service.py
```

3. **Reinstall Dependencies:**
```bash
# Frontend
cd frontend
rm -rf node_modules
npm install

# Backend
cd backend
pip install -r requirements.txt
```

---

## 📞 Need More Help?

### Provide This Info:

1. **Backend ML Status:**
```bash
curl http://localhost:8000/api/v1/risk/ml/status
```

2. **Risk API Response:**
```bash
curl http://localhost:8000/api/v1/risk/{document-id}
```

3. **Frontend Console Logs:**
- Screenshot of browser console
- Any error messages

4. **Backend Logs:**
- Copy last 50 lines from backend terminal

---

## ✅ Success Indicators

You'll know it's fixed when:
1. ✅ No errors in console
2. ✅ Green "ML Active" badge in navbar
3. ✅ ML Insights Card visible in Risk Analysis tab
4. ✅ Shows 4 probability bars (Financial, Environmental, Regulatory, Schedule)
5. ✅ Shows mitigation detection
6. ✅ Shows overall ML score

---

**Start with Step 1 (Restart Backend) - This fixes 90% of issues!**
