# Quick Reference Guide

## 🚀 Getting Started (5 minutes)

### Windows

```batch
cd d:\VPW
start.bat
```

### macOS/Linux

```bash
cd /d/VPW
bash start.sh
```

Then open: **http://localhost**

## 📍 Access Points

| Service             | URL                        | Notes           |
| ------------------- | -------------------------- | --------------- |
| **Frontend**        | http://localhost           | Main UI         |
| **Admin Dashboard** | http://localhost/admin     | Staff interface |
| **Backend API**     | http://localhost:8000      | REST endpoints  |
| **Swagger Docs**    | http://localhost:8000/docs | Interactive API |
| **Database**        | localhost:5432             | PostgreSQL      |
| **Cache**           | localhost:6379             | Redis           |

## 🔧 Common Commands

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop all services
docker-compose down

# Rebuild images
docker-compose build --no-cache

# Access container shell
docker-compose exec backend bash
docker-compose exec postgres psql -U stadium_user -d stadium_crowd_db
```

### Backend

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload

# Run tests
pytest tests/ -v
pytest tests/ --cov=app
```

### Frontend

```bash
# Install dependencies
cd frontend/stadium-app
npm install

# Development server
npm run dev

# Build for production
npm run build

# Preview build
npm run preview
```

## 🔍 Testing the System

### 1. Test Frontend (User App)

1. Open http://localhost
2. View live crowd pulse
3. Toggle "Demo Mode" button
4. Watch pulse score rise to 88%
5. View AI recommendations

### 2. Test Admin Dashboard

1. Go to http://localhost/admin
2. View real-time stats
3. See digital twin visualization
4. Try manual controls (stagger exits, redirect, etc.)

### 3. Test API

```bash
# Health check
curl http://localhost:8000/health

# Crowd status
curl http://localhost:8000/api/crowd/status

# Predict congestion
curl -X POST http://localhost:8000/api/crowd/predict \
  -H "Content-Type: application/json" \
  -d '{"zone_id": 1, "day_of_week": 0, "is_event_day": false}'

# Get exit strategy
curl -X POST http://localhost:8000/api/crowd/exit-strategy \
  -H "Content-Type: application/json" \
  -d '{"crowd_density": 0.75}'
```

### 4. Test WebSocket

```bash
# Using websocat (install: cargo install websocat)
websocat ws://localhost:8000/ws/crowd-pulse

# Or using wscat (npm install -g wscat)
wscat -c ws://localhost:8000/ws/crowd-pulse
```

## 📊 Monitoring

### Check Service Health

```bash
# Backend health
curl http://localhost:8000/health

# Docker service status
docker-compose ps

# View resource usage
docker stats

# Database connectivity
psql -h localhost -U stadium_user -d stadium_crowd_db -c "SELECT 1"

# Redis connectivity
redis-cli -p 6379 PING
```

### View Logs

```bash
# Backend logs (live)
docker-compose logs -f backend

# Frontend build logs
docker-compose logs -f frontend

# Database logs
docker-compose logs -f postgres

# Cache logs
docker-compose logs -f redis

# All services
docker-compose logs -f
```

## 🔧 Environment Configuration

### Set Environment Variables

Create `.env` file in `/d/VPW` (copy from `.env.example`):

```bash
# Database
DATABASE_URL=postgresql://stadium_user:password@localhost:5432/stadium_crowd_db

# Redis
REDIS_URL=redis://:password@localhost:6379

# API
API_PORT=8000

# Frontend
REACT_APP_API_URL=http://localhost:8000

# Groq AI
GROQ_API_KEY=your_key_here
```

## 🐛 Troubleshooting

| Problem                       | Solution                                                   |
| ----------------------------- | ---------------------------------------------------------- |
| **Services won't start**      | Check `.env` exists, ports are free (5432, 6379, 8000, 80) |
| **Database connection error** | Verify DATABASE_URL, ensure postgres is running            |
| **Redis connection failed**   | Check redis service in docker-compose logs                 |
| **WebSocket timeout**         | Check browser console, verify WS endpoint in API           |
| **Port 80 in use**            | Change NGINX port in docker-compose.yml                    |
| **High memory usage**         | Run `docker system prune -a` to clean up                   |
| **Images outdated**           | Run `docker-compose build --no-cache`                      |

## 📋 File Structure Overview

```
VPW/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry
│   │   ├── db/
│   │   │   ├── database.py      # DB connection
│   │   │   └── models.py        # SQLAlchemy models
│   │   ├── services/
│   │   │   ├── ai_service.py    # ML logic
│   │   │   └── cache_service.py # Redis caching
│   │   ├── routes/
│   │   │   ├── crowd.py         # REST API
│   │   │   └── websocket.py     # WebSocket handlers
│   │   └── models/
│   │       └── crowd.py         # Pydantic schemas
│   └── requirements.txt
├── frontend/
│   ├── stadium-app/
│   │   ├── src/
│   │   │   ├── App.jsx          # Main app
│   │   │   ├── main.jsx         # Entry point
│   │   │   ├── pages/
│   │   │   ├── components/
│   │   │   ├── services/
│   │   │   │   └── api.js       # API client
│   │   │   ├── context/
│   │   │   │   └── AppContext.jsx # State
│   │   │   └── hooks/
│   │   ├── index.html
│   │   ├── package.json
│   │   └── vite.config.js
│   ├── nginx.conf
│   └── deployment/
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
├── cloudbuild.yaml
├── .env.example
├── README.md
└── DEPLOYMENT_GUIDE.md
```

## 📚 Learn More

- [Full Documentation](DEPLOYMENT_GUIDE.md)
- [API Documentation](http://localhost:8000/docs) (when running)
- [GitHub Issues](https://github.com/...) (if applicable)

## 💡 Tips & Tricks

- **Hot Reload**: Backend and frontend both support hot reload - just save files
- **Demo Mode**: Toggle in UI to see simulated crowd rush
- **Database Admin**: Use pgAdmin at `localhost:5050` (add if needed)
- **Redis Admin**: Use redis-cli for debugging
- **Browser DevTools**: Check console for WebSocket messages

## 🎯 Next Steps

1. ✅ System running? Go to http://localhost
2. ✅ Test demo mode to see it in action
3. ✅ Explore API at http://localhost:8000/docs
4. ✅ Read [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for production setup
5. ✅ Configure `.env` with your settings
6. ✅ Deploy to Google Cloud when ready

---

Need help? Check logs with `docker-compose logs -f` or see troubleshooting section above.
