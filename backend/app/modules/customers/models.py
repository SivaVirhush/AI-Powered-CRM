from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Record


class Customer(Record, Base):
    __tablename__ = "customers"
    __table_args__ = (CheckConstraint("status IN ('active', 'prospect', 'inactive')", name="ck_customer_status"),)

    name: Mapped[str] = mapped_column(String(180), index=True)
    company: Mapped[str | None] = mapped_column(String(180))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    phone: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(16), index=True)


class Interaction(Record, Base):
    __tablename__ = "customer_interactions"

    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    kind: Mapped[str] = mapped_column(String(24))
    team: Mapped[str] = mapped_column(String(12))
    body: Mapped[str] = mapped_column(Text)
