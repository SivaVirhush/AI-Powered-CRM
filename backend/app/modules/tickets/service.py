from sqlalchemy import select

from app.core.data import apply_fields, assigned_record, fetch, log, persist, serialize, validate_assignee
from app.core.presentation import record_names
from app.core.security import Role
from app.modules.customers.models import Customer
from app.modules.employees.models import User
from app.modules.tickets.models import Ticket, TicketActivity, TicketComment


FIELDS = ("title", "description", "customer_id", "assignee_id", "status", "priority")
COMMENT_FIELDS = ("ticket_id", "actor_id", "body")
ACTIVITY_FIELDS = ("ticket_id", "actor_id", "action", "before", "after")


def event(db, actor, ticket, action, before=None, after=None):
    db.add(TicketActivity(ticket_id=ticket.id, actor_id=actor.id, action=action,
                          before=None if before is None else str(before),
                          after=None if after is None else str(after)))


def ticket_detail(db, ticket):
    def history(model, fields):
        statement = select(model, User.name).join(User, User.id == model.actor_id).where(
            model.ticket_id == ticket.id
        ).order_by(model.id.desc())
        return [{**serialize(item, *fields), "actor_name": name} for item, name in db.execute(statement)]

    return {**record_names(db, [serialize(ticket, *FIELDS)])[0],
            "comments": history(TicketComment, COMMENT_FIELDS),
            "history": history(TicketActivity, ACTIVITY_FIELDS)}


def save_ticket(db, actor, data, ticket_id=None):
    fetch(db, Customer, data.customer_id)
    creating = ticket_id is None
    ticket = Ticket() if creating else assigned_record(db, Ticket, ticket_id, actor, lock=True)
    previous = {field: getattr(ticket, field) for field in ("status", "assignee_id", "priority")}
    if previous["assignee_id"] != data.assignee_id:
        validate_assignee(db, data.assignee_id, Role.SUPPORT)
    changes = data.model_dump()
    edited = any(getattr(ticket, field) != changes[field] for field in ("title", "description", "customer_id"))
    apply_fields(ticket, data)
    db.add(ticket)
    db.flush()
    if creating:
        event(db, actor, ticket, "created")
    elif edited:
        event(db, actor, ticket, "details_updated")
    for field, before in previous.items():
        after = getattr(ticket, field)
        if before != after:
            event(db, actor, ticket, f"{field.removesuffix('_id')}_changed", before, after)
    log(db, actor, "created" if creating else "updated", "ticket", ticket.id)
    db.commit()
    db.refresh(ticket)
    return serialize(ticket, *FIELDS)


def add_comment(db, actor, ticket_id, data):
    ticket = assigned_record(db, Ticket, ticket_id, actor, lock=True)
    event(db, actor, ticket, "comment_added")
    comment = TicketComment(ticket_id=ticket.id, actor_id=actor.id, body=data.body)
    return persist(db, comment, actor, "ticket_comment", COMMENT_FIELDS, created=True)
