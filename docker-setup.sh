#!/bin/bash

# Docker Setup Helper Script for pptxGeneration_alpha
# This script helps set up the Docker environment

set -e

echo "============================================"
echo "  Docker Setup for pptxGeneration_alpha"
echo "============================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null 2>&1; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker is installed"
echo "✓ Docker Compose is available"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found"
    echo ""
    echo "Would you like to create one from the template? (y/n)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        cp .env.docker .env
        echo "✓ Created .env file from template"
        echo ""
        echo "⚠️  IMPORTANT: Edit .env and add your OPENAI_API_KEY"
        echo "   Open .env in a text editor and replace 'your_openai_api_key_here'"
        echo ""
        echo "Press Enter when you've updated the .env file..."
        read -r
    else
        echo "Please create a .env file manually before continuing."
        exit 1
    fi
else
    echo "✓ .env file exists"

    # Check if OPENAI_API_KEY is set
    if grep -q "your_openai_api_key_here" .env; then
        echo "⚠️  WARNING: OPENAI_API_KEY appears to be using the default value"
        echo "   Please update .env with your actual API key"
        echo ""
    fi
fi

echo ""
echo "============================================"
echo "  Ready to Build and Start"
echo "============================================"
echo ""
echo "What would you like to do?"
echo "  1) Build images (without starting)"
echo "  2) Build and start containers"
echo "  3) Start containers (if already built)"
echo "  4) Stop containers"
echo "  5) Stop and remove containers + volumes"
echo "  6) View logs"
echo "  7) Exit"
echo ""
echo -n "Enter choice [1-7]: "
read -r choice

case $choice in
    1)
        echo ""
        echo "Building images..."
        docker-compose build
        echo ""
        echo "✓ Build complete!"
        ;;
    2)
        echo ""
        echo "Building and starting containers..."
        docker-compose up --build -d
        echo ""
        echo "✓ Application started!"
        echo ""
        echo "Frontend: http://localhost:80"
        echo "Backend:  http://localhost:8000"
        echo "API Docs: http://localhost:8000/docs"
        echo ""
        echo "View logs with: docker-compose logs -f"
        ;;
    3)
        echo ""
        echo "Starting containers..."
        docker-compose up -d
        echo ""
        echo "✓ Application started!"
        echo ""
        echo "Frontend: http://localhost:80"
        echo "Backend:  http://localhost:8000"
        echo "API Docs: http://localhost:8000/docs"
        ;;
    4)
        echo ""
        echo "Stopping containers..."
        docker-compose down
        echo "✓ Containers stopped"
        ;;
    5)
        echo ""
        echo "⚠️  This will remove all data including uploaded files and templates!"
        echo "Are you sure? (y/n)"
        read -r confirm
        if [[ "$confirm" =~ ^[Yy]$ ]]; then
            docker-compose down -v
            echo "✓ Containers and volumes removed"
        else
            echo "Cancelled"
        fi
        ;;
    6)
        echo ""
        echo "Showing logs (Ctrl+C to exit)..."
        docker-compose logs -f
        ;;
    7)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
