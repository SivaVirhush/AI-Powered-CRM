from fastapi import APIRouter

from app.core.data import Order, Page, Size, apply_fields, fetch, paginate, persist, search
from app.core.security import Actor, DB
from app.modules.customers.models import Customer, Interaction
from app.modules.customers.schemas import CustomerInput, CustomerStatus, NoteInput
from app.modules.customers.service import FIELDS, NOTE_FIELDS, customer_profile


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("")
def list_customers(db: DB, actor: Actor, q: str = "", status: CustomerStatus | None = None,
                   page: Page = 1, size: Size = 20, order: Order = "newest"):
    conditions = search(q, (Customer.name, Customer.email, Customer.company))
    if status is not None:
        conditions += (Customer.status == status,)
    return paginate(db, Customer, FIELDS, conditions, page, size, order)


@router.post("", status_code=201)
def create_customer(data: CustomerInput, db: DB, actor: Actor):
    customer = Customer(**data.model_dump())
    customer.email = customer.email.lower()
    return persist(db, customer, actor, "customer", FIELDS, created=True)


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: DB, actor: Actor):
    return customer_profile(db, actor, customer_id)


@router.put("/{customer_id}")
def update_customer(customer_id: int, data: CustomerInput, db: DB, actor: Actor):
    customer = fetch(db, Customer, customer_id, lock=True)
    apply_fields(customer, data)
    customer.email = customer.email.lower()
    return persist(db, customer, actor, "customer", FIELDS)


@router.post("/{customer_id}/notes", status_code=201)
def add_note(customer_id: int, data: NoteInput, db: DB, actor: Actor):
    fetch(db, Customer, customer_id)
    note = Interaction(customer_id=customer_id, actor_id=actor.id, kind="note", team=actor.role, body=data.body)
    return persist(db, note, actor, "customer_note", NOTE_FIELDS, created=True)
