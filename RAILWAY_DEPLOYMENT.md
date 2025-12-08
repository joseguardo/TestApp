# Railway Deployment Guide

This guide explains how to deploy the pptxGeneration_alpha Docker application to Railway.

## Prerequisites

1. **Railway Account**: Sign up at [railway.app](https://railway.app)
2. **GitHub Repository**: Your code should be in a GitHub repository
3. **Railway CLI** (optional): `npm install -g @railway/cli`

## Architecture on Railway

Railway will deploy both services:
- **Backend**: FastAPI application (port 8000)
- **Frontend**: Nginx serving React app (port 80)

## Step-by-Step Deployment

### 1. Prepare Your Repository

**A. Create a GitHub Repository**

```bash
cd /Users/joseguardo/Desktop/NITIDO/testapps/pptxGeneration_alpha
git init
git add .
git commit -m "Initial commit for Railway deployment"
git remote add origin https://github.com/YOUR_USERNAME/pptxGeneration_alpha.git
git push -u origin main
```

**Important**: The build context needs to be `/NITIDO/` not `/pptxGeneration_alpha/`, so you need to **push the entire NITIDO directory** or restructure.

**Option A - Push NITIDO directory (Recommended)**:
```bash
cd /Users/joseguardo/Desktop/NITIDO
git init
git add testapps/pptxGeneration_alpha tools .dockerignore
git commit -m "Railway deployment setup"
git remote add origin https://github.com/YOUR_USERNAME/nitido-pptx.git
git push -u origin main
```

### 2. Create Railway Project

**Via Railway Dashboard:**

1. Go to [railway.app/new](https://railway.app/new)
2. Click "Deploy from GitHub repo"
3. Select your repository
4. Railway will detect Docker configuration

**Via Railway CLI:**

```bash
railway login
railway init
railway link
```

### 3. Configure Backend Service

**A. Create `railway.json` for Backend**

Create this file at `/testapps/pptxGeneration_alpha/backend/railway.json`:

```json
{
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "testapps/pptxGeneration_alpha/backend/Dockerfile",
    "dockerContext": "."
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 100,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

**B. Set Environment Variables**

In Railway dashboard, add these variables for the backend service:

```bash
OPENAI_API_KEY=your_openai_api_key_here
ENVIRONMENT=production
PORT=8000
PYTHONUNBUFFERED=1
```

**C. Add Persistent Volume**

Railway provides persistent volumes:
1. In Railway dashboard → Backend service → Settings
2. Click "Volumes"
3. Add volume: `/NITIDO/testapps/pptxGeneration_alpha/backend/storage`
4. Set size: 1GB (or more as needed)

### 4. Configure Frontend Service

**A. Create `railway.json` for Frontend**

Create this file at `/testapps/pptxGeneration_alpha/frontend/railway.json`:

```json
{
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "testapps/pptxGeneration_alpha/frontend/Dockerfile",
    "dockerContext": "."
  },
  "deploy": {
    "startCommand": "nginx -g 'daemon off;'",
    "healthcheckPath": "/health",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

**B. Update Frontend Dockerfile for Railway**

Railway assigns random ports, but nginx expects port 80. Update the frontend Dockerfile:

```dockerfile
# Add this near the end, before CMD
ENV PORT=80
EXPOSE $PORT

# Update nginx config to use PORT variable (or keep as 80 and Railway will proxy)
```

**C. Set Build Arguments**

Set the API URL to point to backend service:
```bash
VITE_API_URL=${{BACKEND_SERVICE.RAILWAY_PUBLIC_URL}}
```

### 5. Update Backend for Railway Port

Railway assigns dynamic ports via `$PORT` environment variable. Update the backend startup:

**Option A: Update Dockerfile CMD** (Recommended)

Edit `/testapps/pptxGeneration_alpha/backend/Dockerfile`:

```dockerfile
# Change from:
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# To:
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

**Option B: Use Railway Start Command**

In Railway dashboard → Backend → Settings → Start Command:
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### 6. Handle Build Context Issue

Since your Dockerfiles expect the NITIDO directory as context, you have two options:

**Option A: Modify docker-compose.yml for Railway**

Create `/railway.toml`:

```toml
[build]
builder = "dockerfile"
dockerfilePath = "testapps/pptxGeneration_alpha/backend/Dockerfile"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
```

**Option B: Restructure for Railway**

Create two separate Railway services with individual Dockerfiles that don't require parent context.

### 7. Deploy to Railway

**Via Dashboard:**
1. Push code to GitHub
2. Railway auto-deploys on push
3. Check deployment logs

**Via CLI:**
```bash
railway up
```

### 8. Configure Custom Domain (Optional)

1. Railway provides a free `.railway.app` domain
2. Add custom domain in Settings → Domains
3. Update DNS records as instructed

## Railway-Specific Configuration Files

### Create `railway.toml` (Root of Project)

```toml
[build]
builder = "dockerfile"

[deploy]
numReplicas = 1
healthcheckPath = "/health"
healthcheckTimeout = 100
restartPolicyType = "ON_FAILURE"
```

### Create `.railwayignore`

```
.git
.gitignore
node_modules
__pycache__
*.pyc
.env
*.log
.DS_Store
.vscode
.idea
```

## Important Railway Considerations

### 1. **Multi-Service Deployment**

Railway treats each Dockerfile as a separate service. You'll need to:

**Option A: Monorepo with Multiple Services**
- Create two services in Railway dashboard
- Point both to same GitHub repo
- Configure different Dockerfile paths

**Option B: Separate Repositories**
- Split frontend and backend into separate repos
- Deploy as independent Railway services

### 2. **Service Communication**

Backend and frontend need to communicate:

```bash
# Frontend needs backend URL
VITE_API_URL=https://your-backend.railway.app

# Or use Railway's internal DNS
VITE_API_URL=${{BACKEND_SERVICE.RAILWAY_PRIVATE_DOMAIN}}
```

### 3. **Storage Persistence**

Railway volumes persist data across deployments:
- Backend storage: Use Railway volume
- File uploads persist
- Database: Consider Railway PostgreSQL plugin

### 4. **Costs**

Railway pricing:
- **Starter Plan**: $5/month (500 hours)
- **Developer Plan**: $20/month (included resources)
- Volume storage: Additional cost

## Deployment Workflow

### Initial Deployment

```bash
# 1. Ensure code is committed
git add .
git commit -m "Railway deployment configuration"
git push origin main

# 2. Railway auto-deploys
# Monitor at: railway.app/project/your-project

# 3. Check logs
railway logs --service backend
railway logs --service frontend
```

### Updates

```bash
# Railway auto-deploys on git push
git add .
git commit -m "Update application"
git push origin main
```

## Environment Variables Reference

### Backend Service

| Variable | Value | Required |
|----------|-------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |
| `ENVIRONMENT` | `production` | Yes |
| `PORT` | Assigned by Railway | Auto |
| `PYTHONUNBUFFERED` | `1` | Recommended |
| `RAILWAY_STATIC_URL` | Auto-assigned | Auto |

### Frontend Service

| Variable | Value | Required |
|----------|-------|----------|
| `VITE_API_URL` | Backend service URL | Yes |
| `PORT` | `80` | Yes |

## Troubleshooting

### Build Fails: "Cannot find tools directory"

**Problem**: Build context is wrong

**Solution**:
1. Ensure entire NITIDO directory is in repo
2. Update Dockerfile paths to be relative to repo root
3. Set correct `dockerContext` in railway.json

### Backend Unreachable from Frontend

**Problem**: CORS or network configuration

**Solution**:
1. Verify CORS allows Railway domains
2. Use Railway's internal networking: `${{SERVICE_NAME.RAILWAY_PRIVATE_DOMAIN}}`
3. Check backend logs for connection attempts

### Storage Not Persisting

**Problem**: Volume not mounted

**Solution**:
1. Add volume in Railway dashboard
2. Mount to `/NITIDO/testapps/pptxGeneration_alpha/backend/storage`
3. Verify permissions in Dockerfile

### Port Binding Error

**Problem**: Hardcoded ports

**Solution**:
```bash
# Use Railway's PORT variable
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

## Alternative: Single Service Deployment

Deploy as single service using nginx as reverse proxy:

1. Create combined Dockerfile
2. Use nginx to proxy `/api` to backend
3. Serve frontend static files
4. Single Railway service (simpler, cheaper)

## Monitoring & Logs

```bash
# View logs
railway logs

# Specific service
railway logs --service backend

# Follow logs
railway logs --follow

# Metrics
railway status
```

## Scaling

Railway auto-scales within plan limits:
```bash
# Scale replicas (Pro plan)
railway scale --replicas 2
```

## Backup Strategy

Railway doesn't auto-backup volumes:

```bash
# SSH into service
railway run bash

# Manual backup
tar czf backup.tar.gz /NITIDO/testapps/pptxGeneration_alpha/backend/storage

# Download via Railway CLI
railway run cat backup.tar.gz > local-backup.tar.gz
```

## Production Checklist

- [ ] All environment variables set
- [ ] OPENAI_API_KEY configured
- [ ] Volume mounted for storage
- [ ] CORS configured correctly
- [ ] Health checks working
- [ ] Custom domain configured (optional)
- [ ] Monitoring enabled
- [ ] Backup strategy in place
- [ ] Logs reviewed for errors

## Cost Optimization

1. **Use starter plan** for low traffic
2. **Optimize image size** (already done with multi-stage builds)
3. **Use volume efficiently** (set size limits)
4. **Monitor usage** in Railway dashboard

## Next Steps

1. Push code to GitHub
2. Connect Railway to repository
3. Configure environment variables
4. Deploy and test
5. Monitor logs and metrics
6. Set up custom domain

## Support

- Railway Docs: [docs.railway.app](https://docs.railway.app)
- Railway Discord: [discord.gg/railway](https://discord.gg/railway)
- Railway Status: [status.railway.app](https://status.railway.app)
