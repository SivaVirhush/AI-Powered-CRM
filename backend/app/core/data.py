from typing import Annotated, Literal

from fastapi import HTTPException, Query
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import func, or_, select

from app.core.security import Role
from app.modules.employees.models import User
from app.modules.system.models import ActivityLog


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Page = Annotated[int, Query(ge=1)]
Size = Annotated[int, Query(ge=1, le=100)]
Order = Literal["newest", "oldest"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


def serialize(record, *fields):
    return {field: getattr(record, field) for field in ("id", "created_at", "updated_at", *fields)}


def fetch(db, model, record_id, *, lock=False):
    statement = select(model).where(model.id == record_id)
    if lock:
        statement = statement.with_for_update()
    record = db.scalar(statement)
    if record is None:
        raise HTTPException(404, "Record not found.")
    return record


def assignment_scope(model, user):
    if user.role == Role.ADMIN:
        return ()
    return (or_(model.assignee_id == user.id, model.assignee_id.is_(None)),)


def assigned_record(db, model, record_id, user, *, lock=False):
    record = fetch(db, model, record_id, lock=lock)
    if user.role != Role.ADMIN and record.assignee_id not in (None, user.id):
        raise HTTPException(404, "Record not found.")
    return record


def validate_assignee(db, assignee_id, role):
    if assignee_id is not None:
        employee = db.scalar(select(User).where(User.id == assignee_id).with_for_update())
        if not employee or not employee.active or employee.role != role:
            raise HTTPException(422, "Choose an active employee from the appropriate team.")


def search(query, columns):
    return (or_(*(column.icontains(query, autoescape=True) for column in columns)),) if query else ()


def paginate(db, model, fields, conditions, page, size, order="newest"):
    total = db.scalar(select(func.count()).select_from(model).where(*conditions))
    sort = model.id.desc() if order == "newest" else model.id.asc()
    records = db.scalars(select(model).where(*conditions).order_by(sort).offset((page - 1) * size).limit(size))
    return {"items": [serialize(record, *fields) for record in records], "total": total, "page": page, "size": size}


def apply_fields(record, data):
    for field, value in data.model_dump().items():
        setattr(record, field, value)


def log(db, actor, action, resource, resource_id=None, detail=None):
    db.add(ActivityLog(actor_id=actor.id, action=action, resource=resource,
                       resource_id=resource_id, detail=detail))


def persist(db, record, actor, resource, fields, *, created=False):
    db.add(record)
    db.flush()
    log(db, actor, "created" if created else "updated", resource, record.id)
    db.commit()
    db.refresh(record)
    return serialize(record, *fields)
