from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Vote


class VoteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def phone_exists(self, phone: str) -> bool:
        return bool(await self.session.scalar(select(Vote.id).where(Vote.phone == phone).limit(1)))

    async def create(self, **data) -> Vote:
        vote = Vote(**data)
        self.session.add(vote)
        await self.session.flush()
        return vote

    async def latest(self, limit: int = 20) -> list[Vote]:
        result = await self.session.execute(select(Vote).order_by(Vote.created_at.desc()).limit(limit))
        return list(result.scalars().all())

    async def count_all(self) -> int:
        return int(await self.session.scalar(select(func.count()).select_from(Vote)) or 0)

    async def count_by_status(self, chat_id: int | None, status: str) -> int:
        q = select(func.count()).select_from(Vote).where(Vote.status == status)
        if chat_id is not None:
            q = q.where(Vote.chat_id == chat_id)
        return int(await self.session.scalar(q) or 0)

    async def count_by_chat(self, chat_id: int) -> int:
        return int(await self.session.scalar(select(func.count()).select_from(Vote).where(Vote.chat_id == chat_id)) or 0)

    async def pending(self) -> list[Vote]:
        result = await self.session.execute(select(Vote).where(Vote.status == "pending").order_by(Vote.created_at.asc()))
        return list(result.scalars().all())
