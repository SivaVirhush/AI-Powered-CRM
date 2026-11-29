from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Record


TICKET_STATUSES = ("open", "in_progress", "waiting_for_customer", "escalated", "resolved", "closed")
PRIORITIES = ("low", "normal", "high", "urgent")


class Ticket(Record, Base):
    __tablename__ = "support_tickets"
    __table_args__ = (
        CheckConstraint("status IN ('open', 'in_progress', 'waiting_for_customer', 'escalated', 'resolved', 'closed')",
                        name="ck_ticket_status"),
        CheckConstraint("priority IN ('low', 'normal', 'high', 'urgent')", name="ck_ticket_priority"),
    )

    title: Mapped[str] = mapped_column(String(180))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(24), index=True)
    priority: Mapped[str] = mapped_column(String(12), index=True)
    description: Mapped[str] = mapped_column(Text)


class TicketComment(Record, Base):
    __tablename__ = "ticket_comments"

    ticket_id: Mapped[int] = mapped_column(ForeignKey("support_tickets.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    body: Mapped[str] = mapped_column(Text)


class TicketActivity(Record, Base):
    __tablename__ = "ticket_activity_history"

    ticket_id: Mapped[int] = mapped_column(ForeignKey("support_tickets.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(30))
    before: Mapped[str | None] = mapped_column(Text)
    after: Mapped[str | None] = mapped_column(Text)
