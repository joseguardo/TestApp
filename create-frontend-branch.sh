#!/bin/bash

# Script to create frontend-deploy branch for Railway deployment
# This branch removes railway.toml to allow Railway to build the frontend service

set -e

echo "============================================"
echo "  Creating Frontend Deploy Branch"
echo "============================================"
echo ""

# Check if we're in a git repo
if [ ! -d ".git" ]; then
    echo "❌ Not a git repository"
    exit 1
fi

# Check if frontend-deploy branch already exists
if git show-ref --verify --quiet refs/heads/frontend-deploy; then
    echo "⚠️  frontend-deploy branch already exists"
    echo ""
    read -p "Delete and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git branch -D frontend-deploy
        echo "✓ Deleted existing frontend-deploy branch"
    else
        echo "Cancelled"
        exit 0
    fi
fi

# Get the current branch name to return to later
CURRENT_BRANCH=$(git branch --show-current)

echo "Creating frontend-deploy branch from current branch..."
git checkout -b frontend-deploy

echo "Removing railway.toml..."
git rm railway.toml

echo "Committing changes..."
git commit -m "Remove railway.toml for frontend deployment

This branch is specifically for deploying the frontend service to Railway.
By removing railway.toml, Railway will not auto-detect backend configuration
and will allow manual configuration of the frontend Dockerfile.

Backend should deploy from main branch which has railway.toml configured."

echo ""
echo "✓ frontend-deploy branch created successfully!"
echo ""
echo "Next steps:"
echo "  1. Push this branch: git push -u origin frontend-deploy"
echo "  2. In Railway, create a new service"
echo "  3. Connect to your GitHub repo"
echo "  4. Select branch: frontend-deploy"
echo "  5. Set Dockerfile path: frontend/Dockerfile"
echo "  6. Set build arg: VITE_API_URL=https://your-backend-url.railway.app"
echo ""
read -p "Push to remote now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Pushing to remote..."
    git push -u origin frontend-deploy
    echo ""
    echo "✓ Branch pushed successfully!"
else
    echo ""
    echo "Remember to push manually: git push -u origin frontend-deploy"
fi

echo ""
echo "Switching back to $CURRENT_BRANCH..."
git checkout "$CURRENT_BRANCH"

echo ""
echo "============================================"
echo "  Setup Complete!"
echo "============================================"
