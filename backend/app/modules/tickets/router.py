from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.data import Order, Page, Size, assigned_record, assignment_scope, paginate, search
from app.core.presentation import page_names
from app.core.security import DB, Role, allow
from app.modules.employees.models import User
from app.modules.tickets.models import Ticket
from app.modules.tickets.schemas import CommentInput, Priority, TicketInput, TicketStatus
from app.modules.tickets.service import FIELDS, add_comment, save_ticket, ticket_detail


router = APIRouter(prefix="/tickets", tags=["Tickets"])
Support = Annotated[User, Depends(allow(Role.SUPPORT))]


@router.get("")
def list_tickets(db: DB, actor: Support, q: str = "", status: TicketStatus | None = None,
                 priority: Priority | None = None, mine: bool = False, page: Page = 1,
                 size: Size = 20, order: Order = "newest"):
    conditions = assignment_scope(Ticket, actor) + search(q, (Ticket.title, Ticket.description))
    if status is not None:
        conditions += (Ticket.status == status,)
    if priority is not None:
        conditions += (Ticket.priority == priority,)
    if mine:
        conditions += (Ticket.assignee_id == actor.id,)
    return page_names(db, paginate(db, Ticket, FIELDS, conditions, page, size, order))


@router.post("", status_code=201)
def create_ticket(data: TicketInput, db: DB, actor: Support):
    return save_ticket(db, actor, data)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: int, db: DB, actor: Support):
    return ticket_detail(db, assigned_record(db, Ticket, ticket_id, actor))


@router.put("/{ticket_id}")
def update_ticket(ticket_id: int, data: TicketInput, db: DB, actor: Support):
    return save_ticket(db, actor, data, ticket_id)


@router.post("/{ticket_id}/comments", status_code=201)
def comment(ticket_id: int, data: CommentInput, db: DB, actor: Support):
    return add_comment(db, actor, ticket_id, data)
