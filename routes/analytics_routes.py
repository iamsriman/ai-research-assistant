from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.database import get_db
from services.analytics_service import get_analytics


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/overview")
def analytics_overview(
    db: Session = Depends(get_db)
):
    return get_analytics(db)