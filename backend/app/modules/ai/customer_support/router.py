from fastapi import APIRouter, Depends

from app.core.security import Role, allow
from app.modules.ai.shared import IntegrationStatus
from .service import integration_status


router = APIRouter(
    prefix="/ai/customer-support",
    tags=["AI Customer Support"],
    dependencies=[Depends(allow(Role.SUPPORT))],
)


@router.get("/status", response_model=IntegrationStatus)
def get_status():
    return integration_status()
