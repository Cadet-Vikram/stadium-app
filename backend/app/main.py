from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes import crowd, websocket
from app.db import init_db
import os

app = FastAPI(
    title="Smart Stadium AI Backend",
    description="Real-time crowd management and prediction system",
    version="1.0.0"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    # Initialize database tables
    init_db()
    print("✅ Database initialized")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(crowd.router, prefix="/api/crowd", tags=["Crowd Management"])
app.include_router(websocket.router, tags=["Real-time Updates"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Smart Stadium AI Backend",
        "version": "1.0.0",
        "endpoints": {
            "crowd_api": "/api/crowd",
            "websocket": "/ws/crowd-pulse",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Smart Stadium AI Backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
