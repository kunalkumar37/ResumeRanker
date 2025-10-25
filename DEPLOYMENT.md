# ATS-Score Deployment Guide

## 🚀 Quick Deployment to Render

### Prerequisites
- GitHub account
- Render account (free)
- Your code pushed to GitHub

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit - ATS-Score application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ats-score.git
git push -u origin main
```

### Step 2: Deploy Backend to Render
1. Go to [render.com](https://render.com)
2. Sign up/Login with GitHub
3. Click "New" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name:** `ats-score-backend`
   - **Environment:** `Python`
   - **Build Command:** `cd backend && pip install -r simple_requirements.txt`
   - **Start Command:** `cd backend && python simple_main.py`
   - **Health Check Path:** `/api/v1/health`
6. Click "Create Web Service"
7. Wait for deployment (2-3 minutes)
8. Note your backend URL: `https://ats-score-backend.onrender.com`

### Step 3: Deploy Frontend to Render
1. In Render dashboard, click "New" → "Static Site"
2. Connect the same GitHub repository
3. Configure:
   - **Name:** `ats-score-frontend`
   - **Build Command:** `cd frontend && npm install && npm run build`
   - **Publish Directory:** `frontend/out`
   - **Environment Variables:**
     - `NEXT_PUBLIC_API_BASE_URL` = `https://ats-score-backend.onrender.com`
4. Click "Create Static Site"
5. Wait for deployment (3-5 minutes)
6. Note your frontend URL: `https://ats-score-frontend.onrender.com`

### Step 4: Test Your Deployment
1. **Backend Health Check:** `https://ats-score-backend.onrender.com/api/v1/health`
2. **Frontend:** `https://ats-score-frontend.onrender.com`
3. **Full Application:** Test the complete flow with sample data

### Step 5: Custom Domain (Optional)
1. In Render dashboard, go to your service
2. Click "Settings" → "Custom Domains"
3. Add your domain
4. Update DNS records as instructed

## 🔧 Troubleshooting

### Backend Issues
- Check Render logs for errors
- Ensure all dependencies are in `simple_requirements.txt`
- Verify health check endpoint works

### Frontend Issues
- Check build logs for errors
- Ensure `NEXT_PUBLIC_API_BASE_URL` is set correctly
- Verify static export is working

### CORS Issues
- Update CORS origins in `simple_main.py`
- Add your frontend domain to allowed origins

## 📊 Monitoring
- Check Render dashboard for service status
- Monitor logs for any errors
- Set up alerts for downtime

## 🔄 Updates
- Push changes to GitHub
- Render will automatically redeploy
- Check deployment status in dashboard
