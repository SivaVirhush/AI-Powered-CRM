from sqlalchemy import func, select

from app.core.data import assignment_scope, serialize
from app.core.security import Role
from app.modules.customers.models import Customer
from app.modules.employees.models import User
from app.modules.leads.models import STAGES, TEMPERATURES, Lead
from app.modules.system.models import ActivityLog
from app.modules.tasks.models import TASK_STATUSES, Task
from app.modules.tickets.models import TICKET_STATUSES, Ticket


LOG_FIELDS = ("actor_id", "action", "resource", "resource_id", "detail")


def count(db, model, *conditions):
    return db.scalar(select(func.count()).select_from(model).where(*conditions))


def breakdown(db, column, keys, *conditions):
    rows = dict(db.execute(select(column, func.count()).where(*conditions).group_by(column)).tuples().all())
    return {key: rows.get(key, 0) for key in keys}


def workload(db, team=None):
    roster = select(User).where(User.role.in_([Role.SALES, Role.SUPPORT])).order_by(User.role, User.name)
    if team:
        roster = roster.where(User.role == team, User.active.is_(True))
    assignments = {}
    for label, model, state, done in (
        ("leads", Lead, Lead.stage, ("converted", "lost")),
        ("tasks", Task, Task.status, ("completed",)),
        ("tickets", Ticket, Ticket.status, ("resolved", "closed")),
    ):
        active_count = func.count().filter(state.not_in(done))
        assignments[label] = {
            employee_id: {"total": total, "open": open_count}
            for employee_id, total, open_count in db.execute(
                select(model.assignee_id, func.count(), active_count)
                .where(model.assignee_id.is_not(None)).group_by(model.assignee_id)
            )
        }
    return [
        {**serialize(user, "name", "role", "active"),
         **{label: counts.get(user.id, {"total": 0, "open": 0}) for label, counts in assignments.items()}}
        for user in db.scalars(roster)
    ]


def recent_activity(db, limit=6):
    rows = db.execute(select(ActivityLog, User.name).join(User, User.id == ActivityLog.actor_id)
                      .order_by(ActivityLog.id.desc()).limit(limit))
    return [{**serialize(item, *LOG_FIELDS), "actor_name": name} for item, name in rows]


def dashboard(db, actor, workspace):
    if workspace == Role.ADMIN:
        return {
            "employees": count(db, User), "customers": count(db, Customer),
            "leads": count(db, Lead), "tickets": count(db, Ticket),
            "active_employees": count(db, User, User.active.is_(True)),
            "follow_ups": count(db, Task, Task.status != "completed"),
            "pipeline": breakdown(db, Lead.stage, STAGES),
            "ticket_statuses": breakdown(db, Ticket.status, TICKET_STATUSES),
            "recent_activity": recent_activity(db),
        }
    if workspace == Role.SALES:
        scope = assignment_scope(Lead, actor)
        pipeline = breakdown(db, Lead.stage, STAGES, *scope)
        task_scope = assignment_scope(Task, actor)
        total = sum(pipeline.values())
        tasks = db.scalars(select(Task).where(*task_scope, Task.status != "completed")
                           .order_by(Task.due_date, Task.id).limit(6))
        return {
            "leads": total, "pipeline": pipeline,
            "temperatures": breakdown(db, Lead.temperature, TEMPERATURES, *scope),
            "assigned": count(db, Lead, Lead.assignee_id == actor.id),
            "conversion_rate": round(100 * pipeline["converted"] / total, 1) if total else 0,
            "task_statuses": breakdown(db, Task.status, TASK_STATUSES, *task_scope),
            "upcoming": [serialize(task, "title", "due_date", "status") for task in tasks],
        }

    scope = assignment_scope(Ticket, actor)
    statuses = breakdown(db, Ticket.status, TICKET_STATUSES, *scope)
    tickets = db.scalars(select(Ticket).where(*scope).order_by(Ticket.id.desc()).limit(6))
    return {
        "tickets": sum(statuses.values()), "ticket_statuses": statuses,
        "assigned": count(db, Ticket, Ticket.assignee_id == actor.id),
        "recent_tickets": [serialize(ticket, "title", "priority", "status") for ticket in tickets],
        "workload": workload(db, Role.SUPPORT),
    }
