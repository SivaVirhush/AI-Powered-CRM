from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.core.data import Order, Page, Size, paginate, search
from app.core.security import Actor, DB, Role, allow
from app.modules.employees.models import User
from app.modules.employees.schemas import EmployeeInput
from app.modules.employees.service import FIELDS, save_employee


router = APIRouter(prefix="/employees", tags=["Employees"])
Admin = Annotated[User, Depends(allow())]


@router.get("/assignable")
def assignable(db: DB, actor: Actor, team: Role):
    if actor.role != Role.ADMIN and actor.role != team:
        return []
    statement = select(User.id, User.name, User.role).where(
        User.active.is_(True), User.role == team
    ).order_by(User.name)
    return [dict(row) for row in db.execute(statement).mappings()]


@router.get("")
def list_employees(db: DB, actor: Admin, q: str = "", role: Role | None = None,
                   active: bool | None = None, page: Page = 1, size: Size = 20, order: Order = "newest"):
    conditions = search(q, (User.name, User.email))
    if role is not None:
        conditions += (User.role == role,)
    if active is not None:
        conditions += (User.active == active,)
    return paginate(db, User, FIELDS, conditions, page, size, order)


@router.post("", status_code=201)
def create_employee(data: EmployeeInput, db: DB, actor: Admin):
    return save_employee(db, actor, data)


@router.put("/{employee_id}")
def update_employee(employee_id: int, data: EmployeeInput, db: DB, actor: Admin):
    return save_employee(db, actor, data, employee_id)
