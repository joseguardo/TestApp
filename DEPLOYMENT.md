# Deployment Guide - Render

This guide covers deploying the PPTX Generation application to Render in the easiest way possible.

## Repository Structure

This repository is **self-contained** with all dependencies bundled:
```
TestApp/
├── backend/          # FastAPI backend
├── frontend/         # React frontend
├── tools/            # Bundled tools package (powerpoint, docx, etc.)
├── docker-compose.yml
├── render.yaml       # Render deployment config
└── README.md
```

## Quick Deployment to Render

### Option 1: Using render.yaml (Easiest)

1. **Fork or Push this repository to GitHub**
   - Already done: https://github.com/joseguardo/TestApp.git

2. **Sign up/Login to Render**
   - Go to [render.com](https://render.com)
   - Connect your GitHub account

3. **Deploy using Blueprint**
   - Click "New +" → "Blueprint"
   - Select the `joseguardo/TestApp` repository
   - Render will automatically detect `render.yaml` and create both services:
     - `pptx-backend` (Backend API)
     - `pptx-frontend` (Frontend Web App)

4. **Set Environment Variables**
   - Go to `pptx-backend` service settings
   - Add environment variable:
     ```
     OPENAI_API_KEY=your_actual_openai_api_key_here
     ```

5. **Update CORS Settings**
   - Once frontend is deployed, note its URL (e.g., `https://pptx-frontend.onrender.com`)
   - Update backend environment variable:
     ```
     ALLOWED_ORIGINS=https://pptx-frontend.onrender.com
     ```

6. **Done!** Your app is live 🎉

---

### Option 2: Manual Deployment

#### Deploy Backend

1. **Create Web Service**
   - Dashboard → "New +" → "Web Service"
   - Connect GitHub repo: `joseguardo/TestApp`
   - Configure:
     - **Name**: `pptx-backend`
     - **Runtime**: Docker
     - **Dockerfile Path**: `./backend/Dockerfile`
     - **Docker Context**: `.` (root)

2. **Environment Variables**
   ```
   OPENAI_API_KEY=your_key_here
   ENVIRONMENT=production
   PORT=8000
   ```

3. **Deploy** and note the backend URL (e.g., `https://pptx-backend.onrender.com`)

#### Deploy Frontend

1. **Create Web Service**
   - Dashboard → "New +" → "Web Service"
   - Same repo: `joseguardo/TestApp`
   - Configure:
     - **Name**: `pptx-frontend`
     - **Runtime**: Docker
     - **Dockerfile Path**: `./frontend/Dockerfile`
     - **Docker Context**: `.`

2. **Build Arguments**
   - Add build-time environment variable:
     ```
     VITE_API_URL=https://pptx-backend.onrender.com
     ```

3. **Deploy**

4. **Update Backend CORS**
   - Go back to backend service
   - Update `ALLOWED_ORIGINS` with frontend URL

---

## Local Testing with Docker

Before deploying, test locally:

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Edit .env and add your OPENAI_API_KEY
nano .env

# 3. Start with docker-compose
docker-compose up --build

# 4. Access the app
# Frontend: http://localhost:80
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## Environment Variables Reference

### Backend
| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key for AI generation | Yes | - |
| `ENVIRONMENT` | Environment (development/production) | No | production |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | No | http://localhost:80 |
| `PORT` | Port to run backend on | No | 8000 |

### Frontend
| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `VITE_API_URL` | Backend API URL | Yes | http://localhost:8000 |

---

## Architecture

- **Backend**: FastAPI + Python 3.11
  - Tools package (powerpoint, docx, openai clients) bundled at `/app/tools`
  - Storage for templates, analyses, and outputs

- **Frontend**: React + Vite + Nginx
  - Multi-stage Docker build
  - Served via Nginx in production

- **Dependencies**: All bundled in the repository
  - No external repository dependencies
  - Tools package included in build context

---

## Render Free Tier Notes

- **Cold Starts**: Free tier services spin down after 15 minutes of inactivity
  - First request after idle may take 30-60 seconds

- **Upgrade**: For production use, consider Starter plan ($7/month per service)
  - No cold starts
  - Always available
  - Better for user experience

---

## Troubleshooting

### Build Fails - Tools Import Error
- **Solution**: Verify `tools/` directory exists in repo
- Check Dockerfile copies tools correctly:
  ```dockerfile
  COPY tools/setup.py /tmp/tools/setup.py
  COPY tools/src /tmp/tools/src
  ```

### Frontend Can't Reach Backend
- **Check**: CORS settings in backend `ALLOWED_ORIGINS`
- **Check**: Frontend `VITE_API_URL` is correct
- **Check**: Both services are deployed and running

### OPENAI_API_KEY Not Working
- **Check**: Environment variable is set in Render dashboard
- **Check**: Key is valid and has credits
- **Check**: Key doesn't have quotes in Render dashboard

---

## Repository URL
https://github.com/joseguardo/TestApp.git

## Support
For issues or questions, check the [GitHub repository](https://github.com/joseguardo/TestApp).
