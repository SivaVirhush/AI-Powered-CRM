from sqlalchemy import Boolean, CheckConstraint, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, Record


class User(Record, Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('admin', 'sales', 'support')", name="ck_user_role"),)

    name: Mapped[str] = mapped_column(String(180))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(12), index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))
    auth_version: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
