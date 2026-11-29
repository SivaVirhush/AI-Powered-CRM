from fastapi import APIRouter, Depends

from app.core.security import Role, allow
from app.modules.ai.shared import IntegrationStatus
from .service import integration_status


router = APIRouter(
    prefix="/ai/sentiment-churn",
    tags=["Customer Sentiment & Churn Analysis"],
    dependencies=[Depends(allow(Role.SALES))],
)


@router.get("/status", response_model=IntegrationStatus)
def get_status():
    return integration_status()
