# 🚀 Quick Start Guide

## Step 1: Setup Backend

1. Open a terminal/command prompt
2. Navigate to the backend folder:
   ```bash
   cd "c:\Users\SUNIL\Documents\New folder\OneDrive\Desktop\dark patterns in UIUX\backend"
   ```
3. Run the setup script:
   ```bash
   setup_backend.bat
   ```
   This will:
   - Activate virtual environment
   - Install Python dependencies (~5-10 minutes)
   - Install Playwright browsers
   - Create .env file

## Step 2: Setup Frontend

1. Open a **NEW** terminal/command prompt
2. Navigate to the frontend folder:
   ```bash
   cd "c:\Users\SUNIL\Documents\New folder\OneDrive\Desktop\dark patterns in UIUX\frontend"
   ```
3. Run the setup script:
   ```bash
   setup_frontend.bat
   ```
   This will:
   - Install Node.js dependencies (~3-5 minutes)
   - Create .env.local file

## Step 3: Start Backend Server

In the backend terminal, run:
```bash
start_backend.bat
```

Wait for the message: "Application startup complete"

Backend will be running at: **http://localhost:8000**

## Step 4: Start Frontend Server

In the frontend terminal, run:
```bash
start_frontend.bat
```

Wait for the message: "Ready in X seconds"

Frontend will be running at: **http://localhost:3000**

## Step 5: Open the Website

Open your browser and go to:
```
http://localhost:3000
```

You should see the Dark Pattern Detection landing page!

---

## Quick Commands

### Backend
- **Setup**: `cd backend && setup_backend.bat`
- **Start**: `cd backend && start_backend.bat`

### Frontend
- **Setup**: `cd frontend && setup_frontend.bat`
- **Start**: `cd frontend && start_frontend.bat`

---

## Troubleshooting

### Backend won't start
- Make sure Python 3.9+ is installed: `python --version`
- Check if port 8000 is already in use
- Look for error messages in the terminal

### Frontend won't start
- Make sure Node.js 18+ is installed: `node --version`
- Check if port 3000 is already in use
- Try deleting `node_modules` and running setup again

### "Module not found" errors
- Re-run the setup scripts
- Make sure you're in the correct directory

---

## First Time Setup (Estimated Time)

- Backend setup: **10-15 minutes**
- Frontend setup: **5-10 minutes**
- **Total: ~20-25 minutes**

After the first setup, starting the servers takes only **10-30 seconds**!
