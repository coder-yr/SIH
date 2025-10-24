# ✅ CORS Error - Here's Exactly What You Need to Do

## The Problem
Your **backend server is not running** or the CORS configuration isn't working.

## ✅ SOLUTION (3 Simple Steps)

### Step 1: Start Backend Server
Open a **new terminal** and run:

```bash
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

**Keep this terminal open and running!**

### Step 2: Verify Backend is Running
Open in your browser:
```
http://localhost:8000/health
```

You should see:
```json
{"status": "healthy", "message": "System operational"}
```

### Step 3: Test the API
Open in your browser:
```
http://localhost:8000/api/v1/risk/ml/status
```

You should see:
```json
{"status": "available", "message": "ML models are loaded and ready"}
```

---

## 🔧 If Still Getting CORS Errors

### Check These:

1. **Backend Terminal Logs:**
   - Should show: `INFO: Uvicorn running on http://0.0.0.0:8000`
   - Should show: `🚀 DPR Assessment System started successfully!`

2. **Browser Console:**
   - Press `F12` → Console tab
   - Look for red CORS errors

3. **Network Tab:**
   - Press `F12` → Network tab
   - Look for failed requests (red status)

---

## ✅ CORS Configuration Already Fixed

The CORS is properly configured in `backend/app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ← Allows ALL origins (perfect for development)
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
```

---

## 🚨 Troubleshooting

### Issue: "Address already in use"
**Solution:**
```bash
# Find and kill the process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use different port
python -m uvicorn app.main:app --reload --port 8001 --host 0.0.0.0
```

### Issue: "Module not found" errors
**Solution:**
```bash
cd d:\yash\SIH\25185\backend
pip install -r requirements.txt
```

### Issue: Python not found
**Solution:**
Make sure you're in the correct virtual environment:
```bash
# Activate virtual environment
.\venv\Scripts\activate
```

---

## 🎯 Expected Result

After starting the backend:

1. ✅ **Backend Logs:**
   ```
   INFO: Uvicorn running on http://0.0.0.0:8000
   🚀 DPR Assessment System started successfully!
   ```

2. ✅ **Health Check:**
   ```
   http://localhost:8000/health → {"status": "healthy"}
   ```

3. ✅ **No CORS Errors:**
   - Browser console shows no red errors
   - API requests succeed

4. ✅ **ML Insights:**
   - ML Insights Card appears in UI
   - Shows probability scores
   - Shows mitigation detection

---

## 📋 Complete Commands

### Backend (Terminal 1 - Keep Running):
```bash
cd d:\yash\SIH\25185\backend
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

### Frontend (Terminal 2):
```bash
cd d:\yash\SIH\25185\frontend
npm run dev
```

### Browser:
```
http://localhost:3000
```

---

**The key is to start the backend server and keep it running!** 🚀

**Run the backend command now and the CORS errors will be gone!** ✅
