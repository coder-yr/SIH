# ✅ ML Models Not Loading - Quick Fix

## The Good News
1. ✅ ML Insights Card is now showing (my fix worked!)
2. ✅ The 6 model files exist in `ai_models/risk_models/`
3. ✅ Backend is running

## The Problem
The ML models aren't loading, so you see:
> "ML Unavailable - Analysis performed using NLP-based methods"

## ✅ QUICK FIX

### Step 1: Test ML Service
Run this in your backend terminal:

```bash
cd d:\yash\SIH\25185\backend
python -c "from ml.inference.ml_service import get_ml_service; ml = get_ml_service(); print(ml.get_model_info())"
```

**Expected Output:**
```python
{
  'available': True,
  'basic_model_loaded': True,
  'enhanced_model_loaded': True,
  'models_directory': 'd:\\yash\\SIH\\25185\\ai_models\\risk_models'
}
```

### Step 2: Check Backend Logs
When you restart backend, look for:
```
✅ Loaded RiskModel from d:\yash\SIH\25185\ai_models\risk_models
✅ Loaded EnhancedRiskModel
```

Or errors like:
```
⚠️ Could not load RiskModel: [error message]
⚠️ Models directory not found: [path]
```

### Step 3: Restart Backend with Verbose Logging
```bash
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000 --log-level debug
```

---

## 🔍 Common Issues

### Issue 1: Import Error
**Symptom:** Backend logs show `ImportError` or `ModuleNotFoundError`

**Solution:**
```bash
cd d:\yash\SIH\25185\backend
pip install scikit-learn joblib numpy pandas
```

### Issue 2: Path Not Found
**Symptom:** Backend logs show `Models directory not found`

**Solution:** The path should be:
```
d:\yash\SIH\25185\ai_models\risk_models
```

Verify it exists:
```bash
dir d:\yash\SIH\25185\ai_models\risk_models
```

Should show 6 `.joblib` files.

### Issue 3: Model Loading Error
**Symptom:** Backend logs show `Could not load RiskModel: [error]`

**Solution:** Check the error message in logs. Common causes:
- Missing dependencies (scikit-learn, joblib)
- Corrupted model files
- Python version mismatch

---

## 🧪 Manual Test

### Test 1: Check Models Exist
```bash
dir d:\yash\SIH\25185\ai_models\risk_models\*.joblib
```

Should show:
```
environmental_clf.joblib
financial_clf.joblib
mitigation_clf.joblib
overall_reg.joblib
regulatory_clf.joblib
schedule_clf.joblib
```

### Test 2: Load Model Manually
```bash
cd d:\yash\SIH\25185\backend
python
```

Then in Python:
```python
import joblib
import os

models_dir = r"d:\yash\SIH\25185\ai_models\risk_models"
print(f"Directory exists: {os.path.exists(models_dir)}")
print(f"Files: {os.listdir(models_dir)}")

# Try loading one model
model = joblib.load(os.path.join(models_dir, "financial_clf.joblib"))
print(f"Model loaded: {model}")
```

### Test 3: Test ML Service
```python
from ml.inference.ml_service import get_ml_service

ml_service = get_ml_service()
print(f"ML Service: {ml_service}")
print(f"Available: {ml_service.is_available()}")
print(f"Info: {ml_service.get_model_info()}")

# Test prediction
text = "This is a test project with high financial risk"
result = ml_service.predict_risk(text)
print(f"Prediction: {result}")
```

---

## ✅ Expected Result

After fixing, you should see:

### Backend Logs:
```
✅ Loaded RiskModel from d:\yash\SIH\25185\ai_models\risk_models
✅ Loaded EnhancedRiskModel
🚀 DPR Assessment System started successfully!
```

### API Response:
```json
{
  "nlp_insights": {
    "ml_model_used": true,  ← Should be TRUE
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

### UI:
```
┌──────────────────────────────────────┐
│ 🧠 Machine Learning Insights         │
│                    [ML Active ✓]     │  ← Green badge
├──────────────────────────────────────┤
│ AI Risk Predictions                  │
│                                      │
│ Financial      ████████░░ 75%        │
│ Environmental  ████░░░░░░ 45%        │
│ Regulatory     █████░░░░░ 55%        │
│ Schedule       ██████░░░░ 60%        │
│                                      │
│ Mitigation Detection                 │
│ ✓ Strategies detected (65%)          │
│                                      │
│ ML Overall Risk Score                │
│ ↑ 58% Moderate Risk                  │
└──────────────────────────────────────┘
```

---

## 🚨 Still Not Working?

### Check Dependencies
```bash
cd d:\yash\SIH\25185\backend
pip list | findstr "scikit-learn joblib numpy"
```

Should show:
```
joblib          1.3.2
numpy           1.24.3
scikit-learn    1.3.0
```

If missing:
```bash
pip install scikit-learn==1.3.0 joblib==1.3.2 numpy==1.24.3
```

### Check Python Version
```bash
python --version
```

Should be Python 3.8 or higher.

### Reinstall ML Dependencies
```bash
cd d:\yash\SIH\25185\backend
pip uninstall scikit-learn joblib -y
pip install scikit-learn joblib
```

---

## 📋 Quick Checklist

- [ ] 6 `.joblib` files exist in `ai_models/risk_models/`
- [ ] Backend running without errors
- [ ] Dependencies installed (scikit-learn, joblib)
- [ ] Backend logs show "✅ Loaded RiskModel"
- [ ] ML service test returns `available: True`
- [ ] API response has `ml_model_used: true`
- [ ] UI shows green "ML Active" badge

---

## 🎯 Next Steps

1. **Run the ML service test** (Step 1 above)
2. **Check the output** - does it say `available: True`?
3. **If NO:** Check backend logs for error messages
4. **If YES:** Restart backend and test again

---

**Start with Step 1 (Test ML Service) to see what the actual error is!** 🔍
