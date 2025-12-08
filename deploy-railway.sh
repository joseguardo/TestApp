#!/bin/bash

# Railway Deployment Helper Script
# This script helps prepare and deploy to Railway

set -e

echo "============================================"
echo "  Railway Deployment Helper"
echo "============================================"
echo ""

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "⚠️  Railway CLI not found"
    echo ""
    echo "Install it with: npm install -g @railway/cli"
    echo "Or proceed with manual deployment via GitHub"
    echo ""
    read -p "Continue without CLI? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Step 1: Verify Git Repository"
echo "--------------------------------"

# Check if we're in a git repo
if [ ! -d "../../.git" ]; then
    echo "⚠️  Not a git repository"
    echo "Creating git repository in NITIDO directory..."
    cd ../..
    git init
    echo "✓ Git repository initialized"
else
    echo "✓ Git repository found"
fi

echo ""
echo "Step 2: Check Required Files"
echo "--------------------------------"

REQUIRED_FILES=(
    "testapps/pptxGeneration_alpha/railway.toml"
    "testapps/pptxGeneration_alpha/backend/Dockerfile"
    "testapps/pptxGeneration_alpha/frontend/Dockerfile"
    "testapps/pptxGeneration_alpha/docker-compose.yml"
    ".railwayignore"
    ".dockerignore"
)

ALL_EXIST=true
for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "✓ $file"
    else
        echo "✗ $file - MISSING"
        ALL_EXIST=false
    fi
done

if [ "$ALL_EXIST" = false ]; then
    echo ""
    echo "❌ Some required files are missing"
    exit 1
fi

echo ""
echo "Step 3: Environment Variables"
echo "--------------------------------"
echo "You'll need to set these in Railway dashboard:"
echo ""
echo "Backend Service:"
echo "  - OPENAI_API_KEY: your_api_key_here"
echo "  - ENVIRONMENT: production"
echo ""
echo "Frontend Service:"
echo "  - VITE_API_URL: \${{BACKEND.RAILWAY_PUBLIC_URL}}"
echo ""

echo ""
echo "Step 4: Deployment Options"
echo "--------------------------------"
echo ""
echo "Choose deployment method:"
echo "  1) Deploy via Railway CLI (if installed)"
echo "  2) Deploy via GitHub (recommended)"
echo "  3) Show manual deployment instructions"
echo "  4) Exit"
echo ""
read -p "Enter choice [1-4]: " choice

case $choice in
    1)
        if command -v railway &> /dev/null; then
            echo ""
            echo "Deploying via Railway CLI..."
            railway login
            railway init
            railway up
            echo ""
            echo "✓ Deployment initiated!"
            echo "Monitor at: https://railway.app"
        else
            echo "❌ Railway CLI not installed"
            exit 1
        fi
        ;;
    2)
        echo ""
        echo "GitHub Deployment Steps:"
        echo ""
        echo "1. Push code to GitHub:"
        echo "   cd ../.."
        echo "   git add ."
        echo "   git commit -m 'Railway deployment setup'"
        echo "   git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git"
        echo "   git push -u origin main"
        echo ""
        echo "2. In Railway dashboard:"
        echo "   - Click 'New Project'"
        echo "   - Select 'Deploy from GitHub repo'"
        echo "   - Choose your repository"
        echo "   - Railway will auto-detect Docker configuration"
        echo ""
        echo "3. Create two services:"
        echo "   - Backend: Point to backend/Dockerfile"
        echo "   - Frontend: Point to frontend/Dockerfile"
        echo ""
        echo "4. Set environment variables (see Step 3 above)"
        echo ""
        echo "5. Add volume for backend:"
        echo "   - Path: /NITIDO/testapps/pptxGeneration_alpha/backend/storage"
        echo "   - Size: 1GB+"
        echo ""
        ;;
    3)
        cat << 'EOF'

Manual Deployment Instructions
===============================

1. PREPARE REPOSITORY
   cd /Users/joseguardo/Desktop/NITIDO
   git init
   git add testapps/pptxGeneration_alpha tools .dockerignore .railwayignore
   git commit -m "Initial commit"
   git remote add origin YOUR_GITHUB_REPO_URL
   git push -u origin main

2. CREATE RAILWAY PROJECT
   - Go to https://railway.app/new
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. CONFIGURE BACKEND SERVICE
   - Service name: pptx-backend
   - Dockerfile: testapps/pptxGeneration_alpha/backend/Dockerfile
   - Root directory: /
   - Environment variables:
     * OPENAI_API_KEY: your_key
     * ENVIRONMENT: production
   - Add volume: /NITIDO/testapps/pptxGeneration_alpha/backend/storage

4. CONFIGURE FRONTEND SERVICE
   - Service name: pptx-frontend
   - Dockerfile: testapps/pptxGeneration_alpha/frontend/Dockerfile
   - Root directory: /
   - Environment variables:
     * VITE_API_URL: ${{BACKEND.RAILWAY_PUBLIC_URL}}

5. DEPLOY
   - Push code to GitHub
   - Railway auto-deploys
   - Monitor logs in Railway dashboard

6. ACCESS APPLICATION
   - Frontend: https://pptx-frontend.railway.app
   - Backend: https://pptx-backend.railway.app

For detailed guide, see: RAILWAY_DEPLOYMENT.md

EOF
        ;;
    4)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "============================================"
echo "  Deployment Preparation Complete"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. Review RAILWAY_DEPLOYMENT.md for full guide"
echo "  2. Set environment variables in Railway"
echo "  3. Monitor deployment logs"
echo "  4. Test the deployed application"
echo ""
