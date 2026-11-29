from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Record


STAGES = ("new", "contacted", "qualified", "proposal", "negotiation", "converted", "lost")
TEMPERATURES = ("hot", "warm", "cold")


class Lead(Record, Base):
    __tablename__ = "leads"
    __table_args__ = (
        CheckConstraint("stage IN ('new', 'contacted', 'qualified', 'proposal', 'negotiation', 'converted', 'lost')",
                        name="ck_lead_stage"),
        CheckConstraint("temperature IN ('hot', 'warm', 'cold')", name="ck_lead_temperature"),
    )

    title: Mapped[str] = mapped_column(String(180))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    stage: Mapped[str] = mapped_column(String(16), index=True)
    temperature: Mapped[str] = mapped_column(String(8), index=True)
    description: Mapped[str | None] = mapped_column(Text)


class LeadAssignment(Record, Base):
    __tablename__ = "lead_assignments"

    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    previous_assignee_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
