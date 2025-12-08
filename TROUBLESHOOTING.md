# Troubleshooting Health Check Failures

## Problem: "Service Unavailable" during Railway health checks

Both backend and frontend failing with "1/1 replicas never became healthy!"

## Diagnosis Steps

### 1. Check Railway Logs (Most Important!)

**In Railway Dashboard:**
1. Go to your service (backend or frontend)
2. Click **"Deployments"** tab
3. Click on the failed deployment
4. Click **"View Logs"**

**Look for:**
- Import errors
- Missing dependencies
- Port binding errors
- Startup crashes
- "Application startup complete" message

### 2. Common Issues & Solutions

---

## Solution 1: Increase Health Check Timeout ⏱️

**Problem:** App takes longer than 100s to start (installing packages, loading models, etc.)

**Solution:** Already updated in `railway.toml`:
```toml
healthcheckTimeout = 300  # Increased from 100 to 300 seconds
```

**In Railway Dashboard (for frontend):**
1. Go to frontend service → **Settings**
2. Scroll to **Health Check**
3. Set **Timeout**: `300` seconds
4. **Path**: `/health`

---

## Solution 2: Missing OPENAI_API_KEY (Backend Only)

**Problem:** Backend crashes if trying to initialize OpenAI client without API key

**Check:** Railway logs show error related to OpenAI

**Solution:**
1. Backend service → **Variables** tab
2. Add: `OPENAI_API_KEY=sk-your-actual-key`
3. Redeploy

---

## Solution 3: Port Binding Issues

**Problem:** App not binding to Railway's assigned `$PORT`

**Backend - Check logs for:**
```
Uvicorn running on http://0.0.0.0:XXXXX
```

If it shows a hardcoded port instead of Railway's port, that's the issue.

**Solution:** Already fixed in Dockerfile:
```dockerfile
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

**Frontend - Nginx should listen on port 80:**
```nginx
listen 80;
```
Railway automatically maps this to their port. ✅ Already configured.

---

## Solution 4: Dockerfile Health Check Conflict

**Problem:** Railway health check conflicts with Docker HEALTHCHECK

**Solution:** Remove Docker HEALTHCHECK, let Railway handle it

**Update Backend Dockerfile:**

Remove these lines (53-55):
```dockerfile
# HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
#     CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1
```

Railway's health checks are more reliable and better integrated.

---

## Solution 5: Tools Package Import Errors

**Problem:** Backend crashes trying to import `tools` package

**Check logs for:**
```
ModuleNotFoundError: No module named 'tools'
```

**Solution:** Verify Dockerfile copies tools correctly:
```dockerfile
COPY tools/setup.py /tmp/tools/setup.py
COPY tools/src /tmp/tools/src
RUN cd /tmp/tools && pip install -e .
```

**Test locally:**
```bash
docker build -f backend/Dockerfile -t test-backend .
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-test test-backend
```

---

## Solution 6: Large Dependencies (Slow Build)

**Problem:** Installing tools requirements takes too long

**Symptoms:**
- Build succeeds but healthcheck times out
- Logs show "Application startup complete" but too late

**Solutions:**

**A) Optimize Dockerfile (layer caching)**
Already optimized - tools installed first for better caching.

**B) Pre-build without certain packages**
Edit `tools/requirements.txt` - remove heavy packages you don't need:
- `llama-cloud`, `llama-cloud-services`, `llama-index-*` (if not using LlamaIndex)
- `weaviate-client` (if not using Weaviate)
- `anthropic` (if not using Claude)

**C) Use lighter alternatives:**
```txt
# Instead of full pandas
pandas==2.3.3 → pandas==1.5.3  # Older, smaller

# Or remove entirely if not needed
```

---

## Solution 7: Memory Issues

**Problem:** App runs out of memory during startup

**Check Railway logs for:**
```
Killed
OOMKilled
```

**Solution:**
1. Railway service → **Settings** → **Resources**
2. Upgrade memory allocation
3. Or optimize app to use less memory on startup

---

## Solution 8: Disable Healthcheck Temporarily (Debug)

**Problem:** Need to see if app starts without healthcheck pressure

**Solution:**
```toml
# Comment out healthcheck in railway.toml
# healthcheckPath = "/health"
# healthcheckTimeout = 300
```

Deploy and check if service stays up. Then re-enable healthcheck.

---

## Quick Fix Checklist

Try these in order:

### Backend Service
- [ ] Check Railway logs for errors
- [ ] Verify `OPENAI_API_KEY` is set
- [ ] Increase healthcheck timeout to 300s
- [ ] Remove Docker HEALTHCHECK from Dockerfile
- [ ] Test Docker build locally
- [ ] Check port is using `$PORT` variable

### Frontend Service
- [ ] Check Railway logs for errors
- [ ] Verify nginx starts (logs show "nginx: ...")
- [ ] Increase healthcheck timeout to 300s in Dashboard
- [ ] Verify build artifacts exist in `/usr/share/nginx/html`
- [ ] Check nginx.conf is valid

---

## Get More Help

**View Live Logs:**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Link to project
railway link

# View logs
railway logs --service backend
```

**Test Locally with Docker:**
```bash
# Backend
docker build -f backend/Dockerfile -t test-backend .
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-test test-backend

# Test health endpoint
curl http://localhost:8000/health

# Frontend
docker build -f frontend/Dockerfile -t test-frontend .
docker run -p 80:80 test-frontend

# Test health endpoint
curl http://localhost/health
```

**Railway Support:**
- Discord: [discord.gg/railway](https://discord.gg/railway)
- Docs: [docs.railway.app](https://docs.railway.app)

---

## Most Likely Solution

**For your case:** Increase the healthcheck timeout to 300s for both services. Python apps with lots of dependencies (especially ML/AI libraries like `openai`, `llama-index`, etc.) take time to initialize.

The build succeeds (16.24 seconds) but healthcheck starts immediately after build. The app needs time to:
1. Start Python interpreter
2. Import all packages
3. Initialize FastAPI app
4. Bind to port
5. Be ready to respond to `/health`

**This can easily take 60-120 seconds** with your dependencies.
