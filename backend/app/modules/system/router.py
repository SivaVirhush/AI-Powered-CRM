from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr
from sqlalchemy import select

from app.core.data import Input, Order, Page, Size, apply_fields, paginate, persist, serialize
from app.core.security import Actor, DB, Role, allow
from app.modules.employees.models import User
from app.modules.system.models import ActivityLog, CRMSettings
from app.modules.system.service import LOG_FIELDS, dashboard, workload
from app.core.data import Text


router = APIRouter(tags=["Workspace"])
Admin = Annotated[User, Depends(allow())]
SETTINGS_FIELDS = ("organization_name", "support_email")


class SettingsInput(Input):
    organization_name: Text
    support_email: EmailStr | None = None


@router.get("/dashboard/{workspace}")
def workspace_dashboard(workspace: Role, db: DB, actor: Actor):
    if actor.role not in (Role.ADMIN, workspace):
        raise HTTPException(403, "Your role does not have access to this workspace.")
    return dashboard(db, actor, workspace)


@router.get("/teams")
def teams(db: DB, actor: Admin):
    return workload(db)


@router.get("/activity")
def activity(db: DB, actor: Admin, page: Page = 1, size: Size = 20, order: Order = "newest"):
    result = paginate(db, ActivityLog, LOG_FIELDS, (), page, size, order)
    actor_ids = {item["actor_id"] for item in result["items"]}
    names = dict(db.execute(select(User.id, User.name).where(User.id.in_(actor_ids))).tuples().all())
    for item in result["items"]:
        item["actor_name"] = names[item["actor_id"]]
    return result


@router.get("/settings")
def get_settings(db: DB, actor: Admin):
    record = db.get(CRMSettings, 1)
    return serialize(record, *SETTINGS_FIELDS) if record else {
        "organization_name": "AI Powered CRM", "support_email": None,
    }


@router.put("/settings")
def update_settings(data: SettingsInput, db: DB, actor: Admin):
    record = db.scalar(select(CRMSettings).where(CRMSettings.id == 1).with_for_update())
    if record is None:
        record = CRMSettings(id=1)
    apply_fields(record, data)
    return persist(db, record, actor, "settings", SETTINGS_FIELDS)


@router.get("/organization")
def organization(db: DB, actor: Actor):
    record = db.get(CRMSettings, 1)
    return {"name": record.organization_name if record else "AI Powered CRM"}
