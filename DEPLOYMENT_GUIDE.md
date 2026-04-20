# Venue Crowd Control System (VPW)

A production-ready AI-powered stadium crowd management system with real-time WebSocket updates, ML-based predictions, and gamified user engagement.

## Features

- **Real-time Crowd Monitoring**: WebSocket-powered live crowd pulse and heatmap visualizations
- **AI/ML Predictions**: Dual-model (Linear Regression + Random Forest) crowd congestion prediction
- **Smart Exit Routing**: Intelligent exit recommendations based on crowd density
- **Voice AI Integration**: Groq API for natural language queries about crowd status
- **Emergency Management**: Real-time emergency detection and alerts with severity levels
- **Gamification**: Reward points system to incentivize user participation
- **Multi-zone Architecture**: Independent crowd management for 6+ stadium zones
- **Digital Twin**: Visualization of stadium layout with real-time density overlay
- **Accessibility Mode**: WCAG-compliant interface with high contrast and screen reader support
- **Admin Dashboard**: Mission control interface for staff with manual zone controls
- **Responsive Design**: Mobile-first UI with Framer Motion animations

## Technology Stack

### Backend

- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **ORM**: SQLAlchemy 2.0
- **ML**: scikit-learn (LinearRegression, RandomForestRegressor)
- **Real-time**: WebSockets, Socket.io
- **Cloud**: Google Cloud Run / GKE

### Frontend

- **Framework**: React 19 with Vite
- **State Management**: Context API
- **HTTP Client**: Axios
- **Real-time**: Socket.io Client
- **Animations**: Framer Motion
- **UI Components**: Lucide React
- **Charts**: Recharts
- **Styling**: CSS-in-JS with inline styles

### Infrastructure

- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Kubernetes (GKE)
- **CI/CD**: Google Cloud Build
- **Monitoring**: Prometheus-compatible endpoints

## Project Structure

```
VPW/
├── backend/
│   ├── app/
│   │   ├── db/
│   │   │   ├── database.py       # PostgreSQL connection
│   │   │   ├── models.py         # SQLAlchemy ORM models
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   ├── ai_service.py     # ML predictions
│   │   │   └── cache_service.py  # Redis caching
│   │   ├── routes/
│   │   │   ├── crowd.py          # REST endpoints
│   │   │   └── websocket.py      # WebSocket handlers
│   │   ├── models/
│   │   │   └── crowd.py          # Pydantic models
│   │   └── main.py               # FastAPI app
│   ├── requirements.txt
│   ├── .dockerignore
│   └── deployment/
│       └── k8s-backend.yaml      # Kubernetes manifests
├── frontend/
│   ├── stadium-app/
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── CharacterAnim.jsx
│   │   │   │   ├── DigitalTwinSim.jsx
│   │   │   │   └── Heatmap.jsx
│   │   │   ├── hooks/
│   │   │   │   └── useSocket.js
│   │   │   ├── services/
│   │   │   │   └── api.js        # API client
│   │   │   ├── context/
│   │   │   │   └── AppContext.jsx  # Global state
│   │   │   ├── pages/
│   │   │   │   ├── UserApp.jsx
│   │   │   │   └── AdminDashboard.jsx
│   │   │   ├── App.jsx
│   │   │   └── main.jsx
│   │   ├── package.json
│   │   └── vite.config.js
│   ├── nginx.conf               # Nginx configuration
│   ├── .dockerignore
│   └── deployment/
│       └── k8s-frontend.yaml    # Kubernetes manifests
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── cloudbuild.yaml
├── .env.example
└── README.md
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- PostgreSQL 16 (or use Docker Compose)
- Redis 7 (or use Docker Compose)

### Local Development with Docker Compose

1. **Clone and setup**:

   ```bash
   cd /d/VPW
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. **Start services**:

   ```bash
   docker-compose up -d
   ```

3. **Access the application**:
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - PostgreSQL: localhost:5432
   - Redis: localhost:6379

4. **Monitor services**:
   ```bash
   docker-compose logs -f backend
   docker-compose logs -f frontend
   ```

### Local Development (Without Docker)

**Backend Setup**:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:password@localhost:5432/stadium_crowd_db"
export REDIS_URL="redis://localhost:6379"
export GROQ_API_KEY="your_groq_api_key"

# Run
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend Setup**:

```bash
cd frontend/stadium-app
npm install
VITE_API_URL=http://localhost:8000 npm run dev
```

## API Endpoints

### Crowd Management

- `GET /api/crowd/status` - Current crowd status
- `GET /api/crowd/analytics` - Historical analytics
- `POST /api/crowd/predict` - Predict congestion
- `POST /api/crowd/exit-strategy` - Get exit recommendations
- `POST /api/crowd/voice-ai` - Voice AI query
- `POST /api/crowd/emergency` - Report emergency
- `GET /api/crowd/alerts` - Get emergency alerts

### WebSocket Endpoints

- `/ws/crowd-pulse` - Stadium-wide crowd updates (2s interval)
- `/ws/heatmap` - Zone density updates (1s interval)
- `/ws/alerts` - Critical alerts (5s interval)
- `/ws/personal/{user_id}` - Personalized recommendations (10s interval)

## Database Models

- **User**: Visitor/staff profiles, accessibility preferences, reward points
- **UserLocation**: Real-time position tracking by zone
- **CrowdData**: Historical crowd metrics per zone
- **PredictionModel**: ML predictions with confidence scores
- **Emergency**: Emergency reports with status tracking
- **Reward**: Gamification rewards log
- **Event**: Stadium events with capacity info

## Deployment

### Cloud Run Deployment

1. **Configure GCP**:

   ```bash
   gcloud config set project YOUR_PROJECT_ID
   gcloud auth configure-docker
   ```

2. **Build and push images**:

   ```bash
   docker build -f Dockerfile.backend -t gcr.io/YOUR_PROJECT_ID/vpw-backend:latest .
   docker build -f Dockerfile.frontend -t gcr.io/YOUR_PROJECT_ID/vpw-frontend:latest .

   docker push gcr.io/YOUR_PROJECT_ID/vpw-backend:latest
   docker push gcr.io/YOUR_PROJECT_ID/vpw-frontend:latest
   ```

3. **Deploy with Cloud Build**:
   ```bash
   gcloud builds submit --config cloudbuild.yaml \
     --substitutions=_REGION=us-central1,_CLUSTER=vpw-cluster
   ```

### GKE Deployment

1. **Create GKE cluster**:

   ```bash
   gcloud container clusters create vpw-cluster \
     --zone us-central1-a \
     --num-nodes 3 \
     --machine-type n1-standard-2
   ```

2. **Deploy manifests**:

   ```bash
   kubectl apply -f backend/deployment/k8s-backend.yaml
   kubectl apply -f frontend/deployment/k8s-frontend.yaml
   ```

3. **Monitor deployment**:
   ```bash
   kubectl get pods -l app=vpw-backend
   kubectl logs -f deployment/vpw-backend
   ```

## Environment Variables

See `.env.example` for complete list. Key variables:

```
# Database
DATABASE_URL=postgresql://user:password@host:5432/db

# Redis
REDIS_URL=redis://:password@host:6379

# API
API_PORT=8000

# Frontend
REACT_APP_API_URL=http://api.stadium.local

# AI/ML
GROQ_API_KEY=your_groq_key

# GCP
GCP_PROJECT_ID=your-project-id
```

## Performance Optimization

- **Caching**: Redis caches predictions, user data, and analytics
- **Connection Pooling**: PostgreSQL connection pooling via SQLAlchemy
- **WebSocket Optimization**: Zone-specific subscriptions reduce message volume
- **Frontend Lazy Loading**: Code splitting with Vite
- **Compression**: Gzip compression in Nginx
- **CDN Ready**: Static assets with long cache headers

## Monitoring & Logging

- **Health Checks**: `/health` endpoint on all services
- **Prometheus Metrics**: Available at `/metrics` (backend)
- **Structured Logging**: JSON format for cloud logging
- **Container Health**: Health checks with automatic restart
- **Auto-scaling**: HPA configured for both backend and frontend

## Security Features

- **Non-root Users**: Containers run as non-root user (UID 1000)
- **Read-only Filesystem**: Frontend runs with read-only filesystem
- **Network Policies**: Kubernetes network policies for pod isolation
- **CORS**: Configurable CORS origins
- **Rate Limiting**: API rate limiting (10-30 req/s per zone)
- **JWT Support**: JWT secret configuration ready
- **TLS Ready**: Nginx configured for HTTPS termination

## Testing

Run backend tests:

```bash
pytest backend/tests -v
pytest backend/tests --cov=app  # With coverage
```

Run integration tests:

```bash
docker-compose exec backend pytest tests/integration
```

## Troubleshooting

### Redis Connection Failed

```bash
# Check Redis is running
docker-compose ps redis
# View Redis logs
docker-compose logs redis
```

### PostgreSQL Connection Error

```bash
# Check database credentials
echo $DATABASE_URL
# Test connection
psql $DATABASE_URL
```

### WebSocket Connection Issues

```bash
# Check browser console for errors
# Verify WebSocket endpoint in API client
# Check Nginx proxy settings for WebSocket upgrade headers
```

### High Memory Usage

```bash
# Check Redis memory
docker exec vpw-redis redis-cli INFO memory
# Clear old cache
docker exec vpw-redis redis-cli FLUSHDB
```

## Performance Benchmarks

- **API Response Time**: < 100ms (p95)
- **WebSocket Latency**: < 50ms
- **Page Load**: < 3s (LCP)
- **Memory per Pod**: Backend 256MB, Frontend 128MB
- **Concurrent Users**: 1000+ per backend instance

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

Proprietary - Venue Crowd Control System

## Support

- **Documentation**: See README.md
- **Issues**: Create GitHub issue
- **Email**: support@stadium.local

## Roadmap

- [ ] Machine learning model optimization
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)
- [ ] Integration with stadium ticketing systems
- [ ] Real-time 3D visualizations
- [ ] Multi-stadium federation
- [ ] Advanced emergency response workflows
