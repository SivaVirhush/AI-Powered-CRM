from fastapi import HTTPException
from sqlalchemy import select

from app.core.data import fetch, persist
from app.core.security import Role, passwords
from app.modules.employees.models import User
from app.modules.leads.models import Lead
from app.modules.tasks.models import Task
from app.modules.tickets.models import Ticket


FIELDS = ("name", "email", "role", "active")
ASSIGNED_MODELS = {Role.SALES: (Lead, Task), Role.SUPPORT: (Ticket,)}


def save_employee(db, actor, data, employee_id=None):
    # Serialize membership changes so two administrators cannot disable each other concurrently.
    administrators = db.scalars(
        select(User).where(User.role == Role.ADMIN, User.active.is_(True)).order_by(User.id).with_for_update()
    ).all()
    if actor.id not in {admin.id for admin in administrators}:
        raise HTTPException(403, "Your administrator access has changed.")
    creating = employee_id is None
    employee = User() if creating else fetch(db, User, employee_id, lock=True)
    if creating and not data.password:
        raise HTTPException(422, "A password is required for new employees.")
    if employee_id == actor.id and (not data.active or data.role != Role.ADMIN):
        raise HTTPException(409, "You cannot deactivate or change the role of your own account.")
    if not creating and data.role != employee.role:
        for model in ASSIGNED_MODELS.get(employee.role, ()):
            if db.scalar(select(model.id).where(model.assignee_id == employee_id).limit(1)):
                raise HTTPException(409, "Reassign this employee’s CRM records before changing their role.")
    if not creating and (data.password or data.role != employee.role or data.active != employee.active):
        employee.auth_version += 1
    for field in ("name", "role", "active"):
        setattr(employee, field, getattr(data, field))
    employee.email = data.email.lower()
    if data.password:
        employee.password_hash = passwords.hash(data.password)
    return persist(db, employee, actor, "employee", FIELDS, created=creating)
