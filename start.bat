@echo off
REM Venue Crowd Control System - Quick Start Script for Windows

echo.
echo 🏟️  Venue Crowd Control System - Startup Script
echo ===============================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed or not in PATH
    echo Please install Docker Desktop from: https://www.docker.com/products/docker-desktop
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose is not installed
    exit /b 1
)

echo ✅ Docker and Docker Compose found
echo.

REM Create .env if it doesn't exist
if not exist .env (
    echo 📄 Creating .env from .env.example...
    copy .env.example .env
    echo ⚠️  Please update .env with your configuration
)

echo.
echo 🚀 Starting services with Docker Compose...
docker-compose down >nul 2>&1
docker-compose up -d

echo.
echo ⏳ Waiting for services to be healthy...
timeout /t 5 /nobreak >nul

echo.
echo 🔍 Checking backend health...
set retry=0
:health_check
if %retry% geq 30 (
    echo ❌ Backend failed to start
    exit /b 1
)

curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    set /a retry=%retry%+1
    echo ⏳ Waiting for backend... ^(!retry!/30^)
    timeout /t 2 /nobreak >nul
    goto health_check
)

echo ✅ Backend is healthy
echo.
echo ✨ All services started successfully!
echo.
echo 📍 Service URLs:
echo    Frontend:  http://localhost
echo    Backend:   http://localhost:8000
echo    API Docs:  http://localhost:8000/docs
echo    PostgreSQL: localhost:5432
echo    Redis:     localhost:6379
echo.
echo 📊 View logs:
echo    Backend:   docker-compose logs -f backend
echo    Frontend:  docker-compose logs -f frontend
echo    Database:  docker-compose logs -f postgres
echo    Cache:     docker-compose logs -f redis
echo.
echo ⛔ Stop services:
echo    docker-compose down
echo.
echo 🎯 Next steps:
echo    1. Open http://localhost in your browser
echo    2. Use the User App or Admin Dashboard
echo    3. Enable Demo Mode to see crowd rush simulation
echo.
