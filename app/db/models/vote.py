from sqlalchemy import BigInteger, Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base, TimestampMixin


class Vote(Base, TimestampMixin):
    __tablename__ = "votes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, index=True)
    phone: Mapped[str] = mapped_column(String(20), index=True)
    project_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    external_vote_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    external_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    paid_amount: Mapped[int] = mapped_column(Integer, default=0)
    is_duplicate_blocked: Mapped[bool] = mapped_column(Boolean, default=False)
