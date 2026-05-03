from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_admin import router as admin_router
from app.api.routes_exceptions import router as exceptions_router
from app.api.routes_investigations import router as investigations_router
from app.api.routes_kpis import router as kpis_router
from app.config import get_settings
from app.database import Base, engine
from app.schemas import HealthOut

settings = get_settings()
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthOut)
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "agent_execution_mode": settings.agent_execution_mode,
    }


app.include_router(exceptions_router)
app.include_router(investigations_router)
app.include_router(kpis_router)
app.include_router(admin_router)

