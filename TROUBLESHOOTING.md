# 🔧 Troubleshooting Guide

## Common Errors and Solutions

### Error: "npm is not recognized"
**Solution:** Install Node.js from https://nodejs.org/ (you have it installed ✓)

### Error: "python is not recognized"
**Solution:** Install Python 3.9+ from https://www.python.org/downloads/

### Error: Package installation fails
**Solution:** 
```cmd
# For frontend
cd frontend
npm cache clean --force
npm install

# For backend
cd backend
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Error: Port already in use
**Solution:**
- Backend (port 8000): Close any other apps using port 8000
- Frontend (port 3000): Close any other apps using port 3000

### Error: Module not found
**Solution:** Make sure you activated the virtual environment:
```cmd
cd backend
venv\Scripts\activate
```

---

## 🚀 SIMPLIFIED STARTUP (Try This First!)

### Step 1: Install Backend Dependencies
Open Command Prompt and run:
```cmd
cd "c:\Users\SUNIL\Documents\New folder\OneDrive\Desktop\dark patterns in UIUX\backend"
venv\Scripts\activate
pip install fastapi uvicorn pydantic pydantic-settings python-multipart aiofiles
```

### Step 2: Install Frontend Dependencies  
Open a NEW Command Prompt and run:
```cmd
cd "c:\Users\SUNIL\Documents\New folder\OneDrive\Desktop\dark patterns in UIUX\frontend"
npm install next react react-dom axios
```

### Step 3: Start Backend (Minimal Mode)
In the backend window:
```cmd
venv\Scripts\activate
python -m app.main
```

### Step 4: Start Frontend
In the frontend window:
```cmd
npm run dev
```

### Step 5: Open Browser
Go to: http://localhost:3000

---

## 📋 What to Do If You See Errors

### Copy the error message and tell me:
1. Which command failed?
2. What error message did you see?
3. Which step were you on?

### Common Error Messages:

**"No module named 'app'"**
- Make sure you're in the backend directory
- Make sure virtual environment is activated

**"Cannot find module 'next'"**
- Run `npm install` in the frontend directory

**"Address already in use"**
- Another program is using the port
- Try closing other applications

---

## 🎯 Quick Test (No AI Models)

Want to test if the basic setup works without waiting for AI models?

Create a simple test file:

**backend/test_server.py:**
```python
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Backend is working!"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Run it:
```cmd
cd backend
venv\Scripts\activate
python test_server.py
```

Then visit: http://localhost:8000

---

## 💡 Alternative: Run Without AI Models (Frontend Only)

If backend setup is too complex, you can see the frontend UI:

1. Go to frontend folder
2. Run `npm install`
3. Run `npm run dev`
4. Visit http://localhost:3000

The UI will work, but analysis won't function without the backend.

---

## Need Help?

Tell me:
- ✅ What command you ran
- ✅ What error you got (copy/paste the error)
- ✅ Which step you're on

I'll help you fix it!
