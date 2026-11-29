from app.modules.customers.models import Customer, Interaction
from app.modules.employees.models import User
from app.modules.leads.models import Lead, LeadAssignment
from app.modules.system.models import ActivityLog, CRMSettings
from app.modules.tasks.models import Task
from app.modules.tickets.models import Ticket, TicketActivity, TicketComment

__all__ = [
    "ActivityLog", "CRMSettings", "Customer", "Interaction", "Lead", "LeadAssignment",
    "Task", "Ticket", "TicketActivity", "TicketComment", "User",
]
