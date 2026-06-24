import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.routers import auth, dishes, menus, optouts, credits, notifications, waste, predictions, analytics

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Mess/Cafeteria Food Waste Reduction Engine — "
                "Predict demand, track waste, reduce food waste by 30-40%.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dishes.router)
app.include_router(menus.router)
app.include_router(optouts.router)
app.include_router(credits.router)
app.include_router(notifications.router)
app.include_router(waste.router)
app.include_router(predictions.router)
app.include_router(analytics.router)

START_TIME = time.time()


@app.get("/api/health", tags=["Health"])
def health_check():
    """Basic health check to verify the API is running."""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "uptime_seconds": round(time.time() - START_TIME, 1),
    }

# Mount the frontend directory to serve the UI
# This MUST be placed at the bottom so it doesn't override the /api endpoints
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
