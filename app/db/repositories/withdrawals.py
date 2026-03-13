from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import WithdrawalRequest


class WithdrawalRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, **data) -> WithdrawalRequest:
        obj = WithdrawalRequest(**data)
        self.session.add(obj)
        await self.session.flush()
        return obj

    async def pending(self) -> list[WithdrawalRequest]:
        result = await self.session.execute(
            select(WithdrawalRequest).where(WithdrawalRequest.status == "pending").order_by(WithdrawalRequest.created_at.asc())
        )
        return list(result.scalars().all())

    async def count_all(self) -> int:
        return int(await self.session.scalar(select(func.count()).select_from(WithdrawalRequest)) or 0)

    async def count_by_chat(self, chat_id: int, status: str | None = None) -> int:
        q = select(func.count()).select_from(WithdrawalRequest).where(WithdrawalRequest.chat_id == chat_id)
        if status:
            q = q.where(WithdrawalRequest.status == status)
        return int(await self.session.scalar(q) or 0)

    async def sum_by_chat(self, chat_id: int, status: str | None = None) -> int:
        q = select(func.coalesce(func.sum(WithdrawalRequest.amount), 0)).where(WithdrawalRequest.chat_id == chat_id)
        if status:
            q = q.where(WithdrawalRequest.status == status)
        return int(await self.session.scalar(q) or 0)
