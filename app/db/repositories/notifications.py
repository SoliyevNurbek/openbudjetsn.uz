from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Notification


class NotificationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def queue(self, text: str) -> Notification:
        obj = Notification(text=text, status="queued")
        self.session.add(obj)
        await self.session.flush()
        return obj

    async def next_queued(self) -> Notification | None:
        result = await self.session.execute(
            select(Notification).where(Notification.status.in_(["queued", "processing"])).order_by(Notification.created_at.asc())
        )
        return result.scalars().first()
