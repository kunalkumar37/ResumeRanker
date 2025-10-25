# Deployment Guide

## Backend Deployment (Render)

1. **Prepare the repository:**
   ```bash
   # Ensure all files are committed
   git add .
   git commit -m "Initial ATS-Score implementation"
   git push origin main
   ```

2. **Deploy to Render:**
   - Go to [Render Dashboard](https://dashboard.render.com)
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Configure the service:
     - **Name:** ats-score-backend
     - **Environment:** Python
     - **Build Command:** `pip install -r requirements.txt && python -m spacy download en_core_web_sm`
     - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - **Health Check Path:** `/api/v1/health`

3. **Set Environment Variables:**
   - `MODEL_CACHE_DIR=/tmp/models`
   - `MAX_UPLOAD_SIZE_MB=10`
   - `KEEP_FILES=false`

4. **Deploy:**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Note the service URL (e.g., `https://ats-score-backend.onrender.com`)

## Frontend Deployment (Vercel)

1. **Prepare the frontend:**
   ```bash
   cd frontend
   npm install
   npm run build
   ```

2. **Deploy to Vercel:**
   - Go to [Vercel Dashboard](https://vercel.com/dashboard)
   - Click "New Project"
   - Import your GitHub repository
   - Configure the project:
     - **Framework Preset:** Next.js
     - **Root Directory:** frontend
     - **Build Command:** `npm run build`
     - **Output Directory:** `.next`

3. **Set Environment Variables:**
   - `NEXT_PUBLIC_API_BASE_URL=https://your-backend-url.onrender.com`

4. **Deploy:**
   - Click "Deploy"
   - Wait for deployment to complete
   - Note the frontend URL (e.g., `https://ats-score.vercel.app`)

## Docker Deployment (Alternative)

### Backend
```bash
cd backend
docker build -t ats-score-backend .
docker run -p 8000:8000 ats-score-backend
```

### Frontend
```bash
cd frontend
docker build -t ats-score-frontend .
docker run -p 3000:3000 ats-score-frontend
```

## Environment Variables

### Backend
- `MODEL_CACHE_DIR`: Directory to cache models (default: `/tmp/models`)
- `MAX_UPLOAD_SIZE_MB`: Maximum file upload size (default: `10`)
- `KEEP_FILES`: Whether to keep uploaded files (default: `false`)

### Frontend
- `NEXT_PUBLIC_API_BASE_URL`: Backend API URL (default: `http://localhost:8000`)

## Health Checks

- Backend: `GET /api/v1/health`
- Frontend: Root path should return the main page

## Monitoring

- Check Render logs for backend issues
- Check Vercel logs for frontend issues
- Monitor API response times and error rates
- Set up alerts for high error rates

## Scaling Considerations

- **Backend:** Upgrade to paid Render plan for better performance
- **Models:** Consider using external model hosting for large scale
- **Database:** Add PostgreSQL for user feedback storage
- **CDN:** Use Vercel's global CDN for frontend assets

## Security

- Enable CORS for production domains only
- Set up rate limiting
- Use HTTPS for all endpoints
- Implement proper error handling to avoid information leakage
