from sqlalchemy import or_, select

from app.core.data import assignment_scope, fetch, serialize
from app.core.security import Role
from app.modules.customers.models import Customer, Interaction
from app.modules.employees.models import User
from app.modules.leads.models import Lead
from app.modules.tickets.models import Ticket


FIELDS = ("name", "company", "email", "phone", "status")
NOTE_FIELDS = ("customer_id", "actor_id", "kind", "team", "body")


def customer_profile(db, actor, customer_id):
    customer = fetch(db, Customer, customer_id)
    notes = select(Interaction, User.name).join(User, User.id == Interaction.actor_id).where(
        Interaction.customer_id == customer_id
    )
    if actor.role != Role.ADMIN:
        notes = notes.where(or_(Interaction.team == actor.role, Interaction.team == Role.ADMIN))
    histories = {}
    for key, model, role, fields in (
        ("leads", Lead, Role.SALES, ("title", "stage", "temperature")),
        ("tickets", Ticket, Role.SUPPORT, ("title", "status", "priority")),
    ):
        if actor.role in (Role.ADMIN, role):
            statement = select(model).where(model.customer_id == customer_id, *assignment_scope(model, actor))
            histories[key] = [serialize(item, *fields) for item in db.scalars(statement.order_by(model.id.desc()))]

    return {
        **serialize(customer, *FIELDS), **histories,
        "interactions": [
            {**serialize(note, *NOTE_FIELDS), "actor_name": name}
            for note, name in db.execute(notes.order_by(Interaction.id.desc()))
        ],
    }
