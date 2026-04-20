#!/bin/bash
# Venue Crowd Control System - Quick Start Script

set -e

echo "🏟️ Venue Crowd Control System - Startup Script"
echo "=============================================="

# Check prerequisites
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ $1 is not installed. Please install it first."
        exit 1
    fi
}

echo "📋 Checking prerequisites..."
check_command "docker"
check_command "docker-compose"

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📄 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
fi

# Start services
echo "🚀 Starting services with Docker Compose..."
docker-compose down 2>/dev/null || true
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check backend health
echo "🔍 Checking backend health..."
for i in {1..30}; do
    if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Backend is healthy"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ Backend failed to start"
        exit 1
    fi
    echo "⏳ Waiting for backend... ($i/30)"
    sleep 2
done

# Display startup info
echo ""
echo "✨ All services started successfully!"
echo ""
echo "📍 Service URLs:"
echo "   Frontend:  http://localhost"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo "   PostgreSQL: localhost:5432"
echo "   Redis:     localhost:6379"
echo ""
echo "📊 View logs:"
echo "   Backend:   docker-compose logs -f backend"
echo "   Frontend:  docker-compose logs -f frontend"
echo "   Database:  docker-compose logs -f postgres"
echo "   Cache:     docker-compose logs -f redis"
echo ""
echo "⛔ Stop services:"
echo "   docker-compose down"
echo ""
echo "🎯 Next steps:"
echo "   1. Open http://localhost in your browser"
echo "   2. Use the User App or Admin Dashboard"
echo "   3. Enable Demo Mode to see crowd rush simulation"
echo ""
