# Railway Deployment Guide

Quick guide for deploying the PPTX Generation application to Railway.

## Repository Structure

This repository is self-contained with the following structure:
```
TestApp/
├── backend/          # FastAPI backend
│   └── Dockerfile
├── frontend/         # React frontend
│   └── Dockerfile
├── tools/            # Bundled tools package
├── railway.toml      # Railway config (backend)
└── docker-compose.yml
```

## Quick Deployment Steps

### 1. Create Railway Project

1. Go to [railway.app](https://railway.app) and sign in
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select `joseguardo/TestApp`

### 2. Configure Backend Service

Railway will automatically detect `railway.toml` and create the backend service.

**Set Environment Variables:**
- Go to your backend service → **Variables** tab
- Add these variables:
  ```
  OPENAI_API_KEY=your_openai_api_key_here
  ENVIRONMENT=production
  ```

**Note:** `PORT` is automatically set by Railway.

### 3. Configure Frontend Service

Create a second service for the frontend:

1. In your Railway project, click **"+ New"** → **"Service"**
2. Select **"GitHub Repo"** → Same repo (`joseguardo/TestApp`)
3. Configure:
   - **Root Directory**: Leave empty
   - **Build Command**: Use Dockerfile
   - **Dockerfile Path**: `frontend/Dockerfile`

**Set Build Arguments:**
- Add this build-time variable:
  ```
  VITE_API_URL=https://your-backend-url.railway.app
  ```
  (Replace with your actual backend URL from step 2)

### 4. Update Backend CORS

Once frontend is deployed:
1. Note the frontend URL (e.g., `https://your-frontend.railway.app`)
2. Update backend environment variables:
   ```
   ALLOWED_ORIGINS=https://your-frontend.railway.app
   ```

### 5. Deploy!

Railway will automatically build and deploy both services. Check the logs for any errors.

---

## Configuration Files

### railway.toml (Backend - Already Configured)
```toml
[build]
builder = "dockerfile"
dockerfilePath = "backend/Dockerfile"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
healthcheckPath = "/health"
healthcheckTimeout = 100
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10
```

### Frontend Configuration (Manual)
Since Railway doesn't support multiple service definitions in one railway.toml, configure the frontend manually in the dashboard as described in Step 3.

---

## Alternative: Using Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Link to project
railway link

# Deploy backend
railway up

# Create frontend service (via dashboard)
```

---

## Environment Variables Reference

### Backend Service
| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Yes | `sk-...` |
| `ENVIRONMENT` | Environment mode | No | `production` |
| `ALLOWED_ORIGINS` | CORS allowed origins | Yes | `https://frontend.railway.app` |
| `PORT` | Port (auto-set by Railway) | Auto | `8000` |

### Frontend Service
| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `VITE_API_URL` | Backend API URL | Yes | `https://backend.railway.app` |

---

## Troubleshooting

### Build Error: "Dockerfile does not exist"
**Problem:** Wrong Dockerfile path

**Solution:**
- For backend: Ensure `dockerfilePath = "backend/Dockerfile"` in railway.toml
- For frontend: Set Dockerfile path to `frontend/Dockerfile` in Railway dashboard

### Build Error: "Cannot find tools directory"
**Problem:** Build context issue

**Solution:** The Dockerfiles expect the repository root as build context. Railway automatically uses the repo root, so this should work. If not:
1. Check that `tools/` directory exists in your repo
2. Verify Dockerfile COPY commands: `COPY tools/ /app/tools/`

### Frontend Can't Reach Backend
**Problem:** CORS or incorrect API URL

**Solution:**
1. Verify `VITE_API_URL` matches backend Railway URL
2. Update backend `ALLOWED_ORIGINS` to include frontend URL
3. Check both services are running in Railway dashboard

### "Port already in use"
**Problem:** Hardcoded port

**Solution:** Railway assigns ports via `$PORT` env var. This is already handled in the Dockerfile:
```dockerfile
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

---

## Storage Persistence

Railway provides persistent volumes:

1. In backend service → **Settings** → **Volumes**
2. Click **"Add Volume"**
3. Mount path: `/app/backend/storage`
4. Size: 1GB (or more as needed)

This persists uploaded templates and generated files across deployments.

---

## Monitoring

- **Logs**: View in Railway dashboard under each service
- **Metrics**: Railway shows CPU, memory, and network usage
- **Health Checks**: Backend has `/health` endpoint

---

## Cost Estimate

Railway pricing (as of 2024):
- **Hobby Plan**: $5/month (500 hours + $5 credit)
- **Pro Plan**: $20/month (more resources)
- **Volume Storage**: ~$0.25/GB/month

Two services (backend + frontend) on Hobby plan ≈ $10-15/month

---

## Production Checklist

- [ ] Backend service deployed and running
- [ ] Frontend service deployed and running
- [ ] `OPENAI_API_KEY` environment variable set
- [ ] `ALLOWED_ORIGINS` includes frontend URL
- [ ] `VITE_API_URL` points to backend URL
- [ ] Health checks passing
- [ ] Persistent volume mounted (optional)
- [ ] Custom domain configured (optional)

---

## Next Steps

1. Deploy and test the application
2. Set up custom domain (optional)
3. Configure monitoring and alerts
4. Set up GitHub auto-deploy workflow

## Support

- Railway Docs: [docs.railway.app](https://docs.railway.app)
- Railway Discord: [discord.gg/railway](https://discord.gg/railway)
- GitHub Issues: [github.com/joseguardo/TestApp/issues](https://github.com/joseguardo/TestApp/issues)
