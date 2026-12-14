from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import assistant_router, auth_router, places_router, trips_router

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="All-India Intelligent Travel Planning & Recommendation System (INR ₹)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False if settings.cors_origin_list == ["*"] else True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(places_router.router)
app.include_router(trips_router.router)
app.include_router(assistant_router.router)


@app.get("/")
def root_info():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "health": "/health",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    db_type = "mysql" if "mysql" in settings.effective_database_url else "sqlite"
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": db_type,
        "llm_provider": settings.resolved_llm_provider,
    }
