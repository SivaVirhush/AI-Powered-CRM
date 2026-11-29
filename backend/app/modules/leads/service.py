from app.core.data import apply_fields, assigned_record, fetch, log, serialize, validate_assignee
from app.core.security import Role
from app.modules.customers.models import Customer
from app.modules.leads.models import Lead, LeadAssignment


FIELDS = ("title", "customer_id", "assignee_id", "stage", "temperature", "description")


def save_lead(db, actor, data, lead_id=None):
    fetch(db, Customer, data.customer_id)
    creating = lead_id is None
    lead = Lead() if creating else assigned_record(db, Lead, lead_id, actor, lock=True)
    previous = lead.assignee_id
    if previous != data.assignee_id:
        validate_assignee(db, data.assignee_id, Role.SALES)
    apply_fields(lead, data)
    db.add(lead)
    db.flush()
    if previous != lead.assignee_id:
        db.add(LeadAssignment(lead_id=lead.id, actor_id=actor.id, previous_assignee_id=previous,
                              assignee_id=lead.assignee_id))
    log(db, actor, "created" if creating else "updated", "lead", lead.id)
    db.commit()
    db.refresh(lead)
    return serialize(lead, *FIELDS)
