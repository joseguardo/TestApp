# Frontend Railway Deployment Fix

## The Problem

When trying to manually configure the frontend service in Railway dashboard with `frontend/Dockerfile`, Railway incorrectly uses the backend Dockerfile instead.

### Root Cause

Railway automatically scans the repository for `railway.toml` and applies its configuration to **ALL** services created from that repository, even when manually specifying a different Dockerfile path. Since `railway.toml` points to `backend/Dockerfile`, every new service defaults to building the backend.

## The Solution: Separate Deployment Branches

Create two branches:
1. **Main branch** (or backend branch): Keeps `railway.toml` for backend deployment
2. **frontend-deploy branch**: Removes `railway.toml` to allow frontend deployment

## Quick Setup

### Option 1: Automated Script (Recommended)

Run the provided script:

```bash
./create-frontend-branch.sh
```

This script will:
- Create the `frontend-deploy` branch
- Remove `railway.toml` from that branch
- Commit the changes
- Optionally push to remote

### Option 2: Manual Setup

```bash
# Create and switch to frontend-deploy branch
git checkout -b frontend-deploy

# Remove railway.toml
git rm railway.toml

# Commit the change
git commit -m "Remove railway.toml for frontend deployment"

# Push to remote
git push -u origin frontend-deploy

# Switch back to main branch
git checkout main  # or your main branch name
```

## Railway Configuration

### Backend Service

1. Create service from GitHub repo
2. Branch: `main` (or your default branch with railway.toml)
3. Railway auto-detects configuration from railway.toml
4. Set environment variables:
   - `OPENAI_API_KEY`: your_api_key
   - `ENVIRONMENT`: production

### Frontend Service

1. Create **NEW** service from GitHub repo
2. **Branch**: `frontend-deploy` ⚠️ **CRITICAL - Must use this branch!**
3. **Dockerfile Path**: `frontend/Dockerfile` (no leading slash)
4. **Build Arguments**:
   - `VITE_API_URL`: `https://your-backend-url.railway.app`

## Why This Works

- **Backend branch has railway.toml** → Railway uses backend Dockerfile
- **Frontend branch has NO railway.toml** → Railway respects manual configuration
- Both branches have identical code, just different configuration files
- Railway deploys from different branches, eliminating conflicts

## Troubleshooting

### "Still using backend Dockerfile"

✅ **Checklist:**
- [ ] You created the frontend service as a **NEW** service (not editing existing)
- [ ] You selected the `frontend-deploy` branch (not main)
- [ ] Dockerfile path is `frontend/Dockerfile` (no `/` prefix)
- [ ] You pushed the `frontend-deploy` branch to GitHub

### "Branch doesn't exist"

Make sure you pushed the branch:

```bash
git checkout frontend-deploy
git push -u origin frontend-deploy
```

### "Want to update frontend code"

Merge changes from main to frontend-deploy:

```bash
git checkout frontend-deploy
git merge main  # or your main branch
git push
```

Railway will auto-redeploy on push.

## Alternative: Remove railway.toml Completely

If you prefer not to use branches, you can:

1. Delete `railway.toml` from main branch
2. Configure both services manually in Railway dashboard

**Pros:** Simpler structure, single branch
**Cons:** All configuration in Railway dashboard (less infrastructure-as-code)

## Verification

After setup, verify in Railway dashboard:

**Backend Service:**
- Shows: `🐍 Python`, `FastAPI`, port 8000
- Build logs show: `Installing backend requirements...`

**Frontend Service:**
- Shows: `Node.js`, `nginx`, port 80
- Build logs show: `Installing node modules...`, `Building with Vite...`

---

**Need help?** Check deployment logs in Railway dashboard or see `RAILWAY_DEPLOYMENT.md` for full guide.
