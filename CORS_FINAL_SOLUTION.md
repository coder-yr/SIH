# ✅ CORS Error - Complete Fix Guide

## The Problem
```
Access to XMLHttpRequest at 'http://127.0.0.1:8000/api/v1/compliance' 
from origin 'http://localhost:3000' has been blocked by CORS policy
```

This happens when:
1. Backend server is not running
2. CORS configuration is incorrect
3. Backend is running on wrong port/IP

---

## ✅ IMMEDIATE SOLUTION

### Step 1: Check if Backend is Running
```bash
# Open new terminal and run:
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

**Keep this terminal open!**

### Step 2: Verify Backend is Working
```bash
# Test in browser or curl:
http://localhost:8000/health
```

Should return:
```json
{"status": "healthy", "message": "System operational"}
```

### Step 3: Test CORS with Risk API
```bash
# Test the risk endpoint:
http://localhost:8000/api/v1/risk/68ee9955bb5fd88e0c97b9d5
```

Should return JSON data (no CORS error).

---

## 🔧 If Still Getting CORS Errors

### Option 1: Frontend Configuration Issue
**File:** `frontend/src/config.ts`

```typescript
// Make sure this matches your backend
export const API_BASE_URL = 'http://localhost:8000/api/v1';
```

### Option 2: Backend CORS Configuration
**File:** `backend/app/main.py`

The CORS is already configured, but let's verify:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for development
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
```

### Option 3: Browser Cache
```bash
# Hard refresh browser
Ctrl + Shift + R

# Or open in incognito mode
```

---

## ✅ VERIFICATION

### Test These URLs:

1. **Health Check:**
```
http://localhost:8000/health
```

2. **ML Status:**
```
http://localhost:8000/api/v1/risk/ml/status
```

3. **Risk Analysis:**
```
http://localhost:8000/api/v1/risk/68ee9955bb5fd88e0c97b9d5
```

4. **Compliance Analysis:**
```
http://localhost:8000/api/v1/compliance
```

---

## 🎯 Expected Result

### Before Fix:
```
❌ CORS policy error
❌ Request blocked
❌ No data loaded
```

### After Fix:
```
✅ No CORS errors
✅ API requests succeed
✅ Data loads correctly
✅ ML Insights Card appears
```

---

## 🚨 Still Not Working?

### Debug Steps:

1. **Check if backend is running:**
```bash
curl -I http://localhost:8000/health
```

2. **Check backend logs for:**
```
INFO: Uvicorn running on http://0.0.0.0:8000
🚀 DPR Assessment System started successfully!
```

3. **Check browser console for exact error**

4. **Try different ports:**
```bash
# Try port 8001 if 8000 is busy
python -m uvicorn app.main:app --reload --port 8001 --host 0.0.0.0
```

---

## 📋 Complete Setup

### Backend Terminal (Keep Running):
```bash
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

### Frontend Terminal:
```bash
cd d:\yash\SIH\25185\frontend
npm run dev
```

### Browser:
```
http://localhost:3000
```

---

## ✅ Success Indicators

1. ✅ Backend shows: `Uvicorn running on http://0.0.0.0:8000`
2. ✅ Health check returns 200 OK
3. ✅ No CORS errors in browser console
4. ✅ API requests succeed
5. ✅ ML Insights Card appears in UI

---

**Start the backend server and keep it running! That's the main fix needed.** 🚀
