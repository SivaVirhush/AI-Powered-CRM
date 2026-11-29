from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.data import Order, Page, Size, assigned_record, assignment_scope, paginate, persist, search, serialize
from app.core.presentation import page_names
from app.core.security import DB, Role, allow
from app.modules.leads.models import Lead
from app.modules.leads.schemas import LeadInput, Stage, StageInput, Temperature
from app.modules.leads.service import FIELDS, save_lead
from app.modules.employees.models import User


router = APIRouter(prefix="/leads", tags=["Leads"])
Sales = Annotated[User, Depends(allow(Role.SALES))]


@router.get("")
def list_leads(db: DB, actor: Sales, q: str = "", stage: Stage | None = None,
               temperature: Temperature | None = None, mine: bool = False, page: Page = 1,
               size: Size = 20, order: Order = "newest"):
    conditions = assignment_scope(Lead, actor) + search(q, (Lead.title, Lead.description))
    if stage is not None:
        conditions += (Lead.stage == stage,)
    if temperature is not None:
        conditions += (Lead.temperature == temperature,)
    if mine:
        conditions += (Lead.assignee_id == actor.id,)
    return page_names(db, paginate(db, Lead, FIELDS, conditions, page, size, order))


@router.post("", status_code=201)
def create_lead(data: LeadInput, db: DB, actor: Sales):
    return save_lead(db, actor, data)


@router.get("/{lead_id}")
def get_lead(lead_id: int, db: DB, actor: Sales):
    return serialize(assigned_record(db, Lead, lead_id, actor), *FIELDS)


@router.put("/{lead_id}")
def update_lead(lead_id: int, data: LeadInput, db: DB, actor: Sales):
    return save_lead(db, actor, data, lead_id)


@router.patch("/{lead_id}/stage")
def update_stage(lead_id: int, data: StageInput, db: DB, actor: Sales):
    lead = assigned_record(db, Lead, lead_id, actor, lock=True)
    lead.stage = data.stage
    return persist(db, lead, actor, "lead", FIELDS)
