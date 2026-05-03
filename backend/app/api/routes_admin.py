from fastapi import APIRouter

from app.schemas import AdminResetResponse
from app.seed import reset_and_seed_database

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/reset-and-seed", response_model=AdminResetResponse)
def reset_and_seed() -> dict:
    reset_and_seed_database()
    return {"status": "success", "message": "Database reset and seeded successfully"}

