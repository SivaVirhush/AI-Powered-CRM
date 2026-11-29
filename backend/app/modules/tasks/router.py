from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.data import Order, Page, Size, apply_fields, assigned_record, assignment_scope, paginate, persist, search, serialize, validate_assignee
from app.core.presentation import page_names
from app.core.security import DB, Role, allow
from app.modules.employees.models import User
from app.modules.leads.models import Lead
from app.modules.tasks.models import Task
from app.modules.tasks.schemas import TaskInput, TaskStatus


router = APIRouter(prefix="/tasks", tags=["Follow-ups"])
Sales = Annotated[User, Depends(allow(Role.SALES))]
FIELDS = ("title", "description", "lead_id", "assignee_id", "due_date", "status")


def save_task(db, actor, data, task, *, created=False):
    if data.lead_id != task.lead_id and data.lead_id is not None:
        assigned_record(db, Lead, data.lead_id, actor)
    if data.assignee_id != task.assignee_id:
        validate_assignee(db, data.assignee_id, Role.SALES)
    apply_fields(task, data)
    return persist(db, task, actor, "task", FIELDS, created=created)


@router.get("")
def list_tasks(db: DB, actor: Sales, q: str = "", status: TaskStatus | None = None,
               page: Page = 1, size: Size = 20, order: Order = "newest"):
    conditions = assignment_scope(Task, actor) + search(q, (Task.title, Task.description))
    if status is not None:
        conditions += (Task.status == status,)
    return page_names(db, paginate(db, Task, FIELDS, conditions, page, size, order))


@router.post("", status_code=201)
def create_task(data: TaskInput, db: DB, actor: Sales):
    return save_task(db, actor, data, Task(), created=True)


@router.get("/{task_id}")
def get_task(task_id: int, db: DB, actor: Sales):
    return serialize(assigned_record(db, Task, task_id, actor), *FIELDS)


@router.put("/{task_id}")
def update_task(task_id: int, data: TaskInput, db: DB, actor: Sales):
    return save_task(db, actor, data, assigned_record(db, Task, task_id, actor, lock=True))
