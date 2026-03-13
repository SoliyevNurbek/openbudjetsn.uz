from sqlalchemy import BigInteger, Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    first_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    balance: Mapped[int] = mapped_column(Integer, default=0)
    votes_count: Mapped[int] = mapped_column(Integer, default=0)
    referrals_count: Mapped[int] = mapped_column(Integer, default=0)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_message: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_section: Mapped[str | None] = mapped_column(String(100), nullable=True)
    external_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    token_expire_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    referred_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True, index=True)
