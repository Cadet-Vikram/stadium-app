# 🏟️ Venue Crowd Control System (VPW)

> **Production-ready AI-powered stadium crowd management system with real-time analytics, smart routing, and gamified engagement.**

[![License](https://img.shields.io/badge/license-Proprietary-red)](#license)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/node.js-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-latest-blue.svg)](https://www.docker.com/)

## 🎯 Overview

VPW is a comprehensive crowd management solution designed for large stadium events. It combines machine learning predictions, real-time WebSocket updates, and an intuitive interface to help venue staff and attendees manage crowd flow efficiently and safely.

### Key Features

| Feature                     | Description                                                           |
| --------------------------- | --------------------------------------------------------------------- |
| 🔴 **Real-time Monitoring** | Live crowd pulse and heatmap with 1-2s latency                        |
| 🤖 **AI/ML Predictions**    | Dual-model (Linear Regression + Random Forest) congestion forecasting |
| 🛣️ **Smart Exit Routing**   | Intelligent exit recommendations based on real-time density           |
| 🎤 **Voice AI Integration** | Groq API for natural language queries about crowd status              |
| 🚨 **Emergency Management** | Automatic emergency detection with severity-tiered alerts             |
| 🎮 **Gamification**         | Reward points system to incentivize user engagement                   |
| 🗺️ **Digital Twin**         | Stadium visualization with real-time density overlay                  |
| ♿ **Accessibility**        | WCAG-compliant interface with high contrast and screen reader support |
| 👨‍💼 **Admin Dashboard**      | Mission control interface for staff with manual zone controls         |
| 📱 **Mobile-First**         | Responsive design optimized for mobile devices                        |

## 🚀 Quick Start

### Using Docker Compose (Recommended)

```bash
# Clone and setup
cd /d/VPW
cp .env.example .env

# Start all services
docker-compose up -d

# Access the application
# Frontend:  http://localhost
# Backend:   http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

### Windows Users

```batch
start.bat
```

### macOS/Linux Users

```bash
bash start.sh
```

## 📋 Prerequisites

- **Docker** & **Docker Compose** 20.10+
- **8GB RAM** minimum
- **10GB disk space**
- Modern web browser (Chrome, Firefox, Safari, Edge)

## 📁 Project Structure

```
VPW/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── db/                # Database layer
│   │   ├── services/          # Business logic
│   │   ├── routes/            # API & WebSocket endpoints
│   │   └── main.py
│   └── requirements.txt
├── frontend/                   # React frontend
│   ├── stadium-app/
│   │   ├── src/
│   │   │   ├── components/    # React components
│   │   │   ├── services/      # API client
│   │   │   ├── context/       # Global state
│   │   │   └── pages/         # Page components
│   │   └── package.json
│   └── nginx.conf
├── docker-compose.yml          # Local development setup
├── Dockerfile.backend          # Backend container
├── Dockerfile.frontend         # Frontend container
├── cloudbuild.yaml            # Google Cloud Build config
├── DEPLOYMENT_GUIDE.md        # Detailed deployment docs
└── README.md                  # This file
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       Nginx (Port 80)                       │
│              (Load Balancing + CORS Handling)               │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                 │
┌──────▼──────────────┐        ┌────────▼─────────────┐
│  React Frontend     │        │  FastAPI Backend     │
│  (Port 3000)        │        │  (Port 8000)         │
│                     │        │                      │
│ • Context API       │        │ • WebSocket          │
│ • Axios Client      │◄──────►│ • REST API           │
│ • Framer Motion     │        │ • ML Predictions     │
│ • Recharts          │        │ • Emergency Alerts   │
└─────────────────────┘        └─────────┬────────────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    │                    │                    │
          ┌─────────▼──────┐   ┌────────▼──────┐  ┌─────────▼──────┐
          │  PostgreSQL    │   │    Redis      │  │  File System   │
          │  (Port 5432)   │   │  (Port 6379)  │  │                │
          │                │   │                │  │ • Models       │
          │ • User data    │   │ • Cache       │  │ • Predictions  │
          │ • Events       │   │ • Sessions    │  │ • Logs         │
          │ • Locations    │   │ • Queue       │  │                │
          │ • Emergencies  │   │               │  │                │
          └────────────────┘   └───────────────┘  └────────────────┘
```

## 🔧 Technology Stack

### Backend

- **Framework**: FastAPI 0.104
- **Server**: Uvicorn
- **Database**: PostgreSQL 16 + SQLAlchemy 2.0
- **Cache**: Redis 7
- **ML**: scikit-learn (Linear Regression + Random Forest)
- **Real-time**: WebSockets, Socket.io
- **API Docs**: Swagger UI

### Frontend

- **Framework**: React 19 with Vite
- **State**: Context API
- **HTTP**: Axios
- **Real-time**: Socket.io Client
- **Animations**: Framer Motion
- **Charts**: Recharts
- **Icons**: Lucide React
- **Build**: Vite 8

### Infrastructure

- **Containers**: Docker + multi-stage builds
- **Orchestration**: Docker Compose (local) / Kubernetes (production)
- **CI/CD**: Google Cloud Build
- **Cloud**: Google Cloud Run / GKE
- **Monitoring**: Prometheus-compatible endpoints

## 📚 API Reference

### REST Endpoints

#### Crowd Management

```
GET    /api/crowd/status               Current crowd status
GET    /api/crowd/analytics            Historical analytics
POST   /api/crowd/predict              Predict congestion
POST   /api/crowd/exit-strategy        Exit recommendations
POST   /api/crowd/voice-ai             Voice AI query
POST   /api/crowd/emergency            Report emergency
GET    /api/crowd/alerts               Get emergency alerts
```

#### User Management

```
GET    /api/users/{id}                 Get user profile
PUT    /api/users/{id}                 Update profile
POST   /api/users/{id}/location        Update location
GET    /api/users/{id}/rewards         Get reward points
POST   /api/users/{id}/rewards         Add reward points
```

### WebSocket Endpoints

```
/ws/crowd-pulse                    Stadium-wide crowd updates (2s)
/ws/heatmap                        Zone density updates (1s)
/ws/alerts                         Critical capacity alerts (5s)
/ws/personal/{user_id}             Personalized recommendations (10s)
```

### Health Checks

```
GET    /health                         Backend health status
GET    /                               API info
```

## 🚢 Deployment

### Local Development

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### Google Cloud Run

```bash
# Build and deploy
gcloud builds submit --config cloudbuild.yaml

# Monitor deployment
gcloud run services list
gcloud run services describe vpw-backend --platform managed
```

### Kubernetes (GKE)

```bash
# Apply manifests
kubectl apply -f backend/deployment/k8s-backend.yaml
kubectl apply -f frontend/deployment/k8s-frontend.yaml

# Monitor
kubectl get pods -l app=vpw-backend
kubectl logs -f deployment/vpw-backend
```

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## 📊 Database Schema

| Table            | Purpose                                               |
| ---------------- | ----------------------------------------------------- |
| `users`          | Visitor/staff profiles with accessibility preferences |
| `user_locations` | Real-time position tracking by zone                   |
| `crowd_data`     | Historical crowd metrics and analytics                |
| `predictions`    | ML predictions with confidence scores                 |
| `emergencies`    | Emergency reports with status tracking                |
| `rewards`        | Gamification rewards log                              |
| `events`         | Stadium events with capacity information              |

## 🔐 Security Features

- ✅ Non-root container users (UID 1000)
- ✅ Read-only filesystems where possible
- ✅ Network policies for pod isolation
- ✅ CORS protection
- ✅ Rate limiting (10-30 req/s)
- ✅ JWT support
- ✅ TLS/HTTPS ready
- ✅ Health checks with auto-restart

## 📈 Performance

| Metric                  | Target                          |
| ----------------------- | ------------------------------- |
| API Response Time (p95) | < 100ms                         |
| WebSocket Latency       | < 50ms                          |
| Page Load (LCP)         | < 3s                            |
| Memory per Pod          | Backend: 256MB, Frontend: 128MB |
| Concurrent Users        | 1000+ per instance              |
| Database Connections    | 50-100 pool                     |
| Cache Hit Rate          | 80%+                            |

## 🧪 Testing

```bash
# Backend tests
pytest backend/tests -v

# With coverage
pytest backend/tests --cov=app

# Integration tests
docker-compose exec backend pytest tests/integration

# Load testing
# (Use tools like k6, Apache JMeter)
```

## 🐛 Troubleshooting

| Issue                   | Solution                                     |
| ----------------------- | -------------------------------------------- |
| Redis connection failed | Check `docker-compose logs redis`            |
| PostgreSQL error        | Verify DATABASE_URL in .env                  |
| WebSocket timeout       | Check browser console, verify proxy settings |
| High memory usage       | Check `docker stats`, clear Redis cache      |
| Port already in use     | Change ports in docker-compose.yml           |

## 📖 Documentation

- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Comprehensive deployment instructions
- **[Backend Docs](backend/README.md)** - Backend API documentation (when created)
- **[Frontend Docs](frontend/README.md)** - Frontend component documentation (when created)
- **[API Docs](http://localhost:8000/docs)** - Interactive Swagger UI (when running)

## 🎯 Usage Examples

### Using the User App

1. Open http://localhost in your browser
2. View live crowd pulse percentage
3. See AI recommendations for exits
4. Enable accessibility mode if needed
5. Toggle demo mode to see rush simulation

### Using the Admin Dashboard

1. Navigate to http://localhost/admin
2. View real-time analytics
3. See digital twin with density overlay
4. Manually control zone gating
5. View incident intelligence feed

### Using the API

```bash
# Get crowd status
curl http://localhost:8000/api/crowd/status

# Predict congestion
curl -X POST http://localhost:8000/api/crowd/predict \
  -H "Content-Type: application/json" \
  -d '{"zone_id": 1, "day_of_week": 0, "is_event_day": true}'

# Query voice AI
curl -X POST http://localhost:8000/api/crowd/voice-ai \
  -H "Content-Type: application/json" \
  -d '{"user_id": "alex", "query": "Which exit should I use?"}'
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is proprietary and confidential. All rights reserved.

## 📞 Support

- 📧 Email: support@stadium.local
- 💬 Issues: Create a GitHub issue
- 📖 Docs: See DEPLOYMENT_GUIDE.md

## 🗺️ Roadmap

- [ ] Advanced ML model optimization
- [ ] Multi-stadium federation
- [ ] Mobile app (React Native)
- [ ] Real-time 3D visualizations
- [ ] Stadium ticketing integration
- [ ] Advanced emergency response workflows
- [ ] Sentiment analysis
- [ ] Predictive capacity planning

## 🙏 Acknowledgments

- FastAPI for excellent async support
- React team for component architecture
- scikit-learn for ML capabilities
- Google Cloud for infrastructure

---

Made with ❤️ for safer, smarter stadiums
