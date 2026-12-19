
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.init_db import init_db

from backend.routers.cameras import router as cameras_router
from backend.routers.vehicles import router as vehicles_router
from backend.routers.events import router as events_router
from backend.routers.reports import router as reports_router
from backend.routers.notifications import router as notifications_router
from backend.routers.watchlist import router as watchlist_router
from backend.routers.camera_stream import router as camera_stream_router


app = FastAPI(
    title="SY OLE Morocco Security API",
    description="Backend API for SY OLE Morocco Security",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_database():
    init_db()


# Register Routers
app.include_router(cameras_router)
app.include_router(vehicles_router)
app.include_router(events_router)
app.include_router(reports_router)
app.include_router(notifications_router)
app.include_router(watchlist_router)
app.include_router(camera_stream_router)


@app.get("/")
def home():
    return {
        "project": "SY OLE Morocco Security",
        "status": "online",
        "message": "Backend API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "api": "operational"
    }
