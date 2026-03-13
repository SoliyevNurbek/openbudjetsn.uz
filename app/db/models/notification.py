from sqlalchemy import Boolean, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base, TimestampMixin


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    text: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="queued")
    cursor_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_sent: Mapped[int] = mapped_column(Integer, default=0)
    is_broadcast: Mapped[bool] = mapped_column(Boolean, default=True)
