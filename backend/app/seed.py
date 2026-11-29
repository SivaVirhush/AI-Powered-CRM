"""Bootstrap a local administrator and optionally seed a fresh database."""
import argparse
from datetime import date, timedelta
from getpass import getpass
import os

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.demo import DEMO_ADMIN_EMAIL, DEMO_PASSWORD
from app.core.security import Role, passwords
from app.database import models
from app.database.session import engine


EMPLOYEES = [
    ("Maya Patel", "maya@example.com", Role.SALES),
    ("Alex Rivera", "alex@example.com", Role.SALES),
    ("Jordan Lee", "jordan@example.com", Role.SUPPORT),
    ("Sam Okafor", "sam@example.com", Role.SUPPORT),
]

ACCOUNTS = [
    ("Olivia Stone", "Northline Studio", "Trade account renewal", "negotiation", "hot", "Delivery date confirmation", "open", "normal"),
    ("Ethan Brooks", "Harbor & Pine", "Spring showroom rollout", "proposal", "hot", "Replacement for damaged sample", "in_progress", "high"),
    ("Nina Shah", "Vela Interiors", "Studio replenishment", "converted", "warm", "Update trade account contact", "resolved", "low"),
    ("Theo Martin", "Common Ground", "Wholesale catalogue inquiry", "contacted", "warm", "Missing item from shipment", "escalated", "urgent"),
    ("Amara Johnson", "Westbrook Goods", "Regional retail partnership", "qualified", "hot", "Request for invoice copy", "waiting_for_customer", "normal"),
    ("Sofia Alvarez", "Forma House", "New collection introduction", "new", "cold", "Confirm collection availability", "closed", "low"),
    ("Kai Chen", "Juniper Works", "Sample kit request", "new", "warm", "Returns label request", "open", "normal"),
    ("Iris Bennett", "Polaris Supply", "Custom furnishing enquiry", "lost", "cold", "Address correction before dispatch", "in_progress", "high"),
]


def seed_demo(db, admin, password):
    employees = [models.User(name=name, email=email, role=role, password_hash=passwords.hash(password))
                 for name, email, role in EMPLOYEES]
    db.add_all(employees)
    db.flush()
    for i, (name, company, lead_title, stage, temperature, ticket_title, status, priority) in enumerate(ACCOUNTS):
        customer = models.Customer(name=name, company=company, email=f"{name.split()[0].lower()}@example.com",
                                   status="active" if i % 3 != 1 else "prospect")
        db.add(customer)
        db.flush()
        sales_id = employees[i % 2].id if i % 3 else None
        support_id = employees[2 + i % 2].id if i % 3 else None
        lead = models.Lead(title=lead_title, stage=stage, temperature=temperature, customer_id=customer.id,
                           assignee_id=sales_id, description=f"Review requirements with {company}.")
        ticket = models.Ticket(title=ticket_title, status=status, priority=priority, customer_id=customer.id,
                               assignee_id=support_id, description=f"{name} contacted support about {ticket_title.lower()}.")
        db.add_all((lead, ticket))
        db.flush()
        if sales_id:
            db.add(models.LeadAssignment(lead_id=lead.id, actor_id=admin.id, assignee_id=sales_id))
        if i < 5:
            db.add(models.Task(title=f"Follow up with {company}", lead_id=lead.id, assignee_id=sales_id,
                               due_date=date.today() + timedelta(days=i + 1),
                               status="completed" if i == 2 else "pending"))
        db.add(models.TicketActivity(ticket_id=ticket.id, actor_id=admin.id, action="created"))
        if i < 4:
            db.add(models.TicketComment(ticket_id=ticket.id, actor_id=admin.id,
                                       body="The customer received an acknowledgement and a next update window."))
            db.add(models.Interaction(customer_id=customer.id, actor_id=admin.id, kind="note", team=Role.ADMIN,
                                      body="The customer prefers email for account updates."))
        for resource, record in (("lead", lead), ("ticket", ticket)):
            db.add(models.ActivityLog(actor_id=admin.id, action="created", resource=resource, resource_id=record.id))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--admin-email")
    parser.add_argument("--admin-name", default="CRM Administrator")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo and settings().app_environment == "production":
        parser.error("Demo seeding requires APP_ENVIRONMENT=development or demo.")
    if not args.demo and not args.admin_email:
        parser.error("--admin-email is required when bootstrapping a regular administrator.")
    public_demo_admin = args.demo and args.admin_email is None
    email = str(TypeAdapter(EmailStr).validate_python(args.admin_email or DEMO_ADMIN_EMAIL)).lower()
    if args.demo and email in {employee[1] for employee in EMPLOYEES}:
        parser.error("Choose a different email from the demo employee addresses.")
    with Session(engine()) as db:
        admin = db.scalar(select(models.User).where(models.User.email == email))
        if admin and (admin.role != Role.ADMIN or not admin.active):
            raise SystemExit("This email belongs to an account that is not an active administrator.")
        has_customers = args.demo and db.scalar(select(models.Customer.id).limit(1)) is not None
        if public_demo_admin and not admin and has_customers:
            parser.error("Use a fresh isolated database for the public demo administrator.")
        if not admin:
            password = DEMO_PASSWORD if public_demo_admin else (
                os.getenv("CRM_SEED_ADMIN_PASSWORD") or getpass("New administrator password: ")
            )
            if password == DEMO_PASSWORD and not args.demo:
                parser.error("Use a unique password when bootstrapping a regular administrator.")
            if not 12 <= len(password) <= 128:
                parser.error("Use a password between 12 and 128 characters.")
            admin = models.User(name=args.admin_name, email=email, role=Role.ADMIN,
                                password_hash=passwords.hash(password))
            db.add(admin)
            db.flush()
            db.add(models.ActivityLog(actor_id=admin.id, action="created", resource="employee", resource_id=admin.id))

        if args.demo and not has_customers:
            demo_password = os.getenv("CRM_SEED_DEMO_PASSWORD") or DEMO_PASSWORD
            if not 12 <= len(demo_password) <= 128:
                parser.error("Use a demo password between 12 and 128 characters.")
            seed_demo(db, admin, demo_password)
        db.commit()
        print(f"Administrator ready: {email}")


if __name__ == "__main__":
    main()
