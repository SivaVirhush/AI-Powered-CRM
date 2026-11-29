from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Record


class ActivityLog(Record, Base):
    __tablename__ = "activity_logs"

    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(32))
    resource: Mapped[str] = mapped_column(String(40), index=True)
    resource_id: Mapped[int | None]
    detail: Mapped[str | None] = mapped_column(Text)


class CRMSettings(Record, Base):
    __tablename__ = "crm_settings"

    organization_name: Mapped[str] = mapped_column(String(180), default="AI Powered CRM")
    support_email: Mapped[str | None] = mapped_column(String(254))
