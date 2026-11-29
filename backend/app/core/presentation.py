from sqlalchemy import select

from app.modules.customers.models import Customer
from app.modules.employees.models import User


def record_names(db, items):
    customer_ids = {item["customer_id"] for item in items if item.get("customer_id")}
    assignee_ids = {item["assignee_id"] for item in items if item.get("assignee_id")}
    customers = dict(db.execute(select(Customer.id, Customer.name).where(Customer.id.in_(customer_ids))).tuples().all()) if customer_ids else {}
    employees = dict(db.execute(select(User.id, User.name).where(User.id.in_(assignee_ids))).tuples().all()) if assignee_ids else {}
    for item in items:
        if "customer_id" in item:
            item["customer_name"] = customers.get(item["customer_id"])
        if "assignee_id" in item:
            item["assignee_name"] = employees.get(item["assignee_id"])
    return items


def page_names(db, result):
    record_names(db, result["items"])
    return result
