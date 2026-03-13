from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def get_or_create(self, user_id: int, **defaults) -> User:
        user = await self.get(user_id)
        if user:
            return user
        user = User(id=user_id, **defaults)
        self.session.add(user)
        await self.session.flush()
        return user

    async def list_non_admins(self) -> list[User]:
        result = await self.session.execute(select(User).where(User.is_admin.is_(False)).order_by(User.updated_at.desc()))
        return list(result.scalars().all())

    async def list_admins(self) -> list[User]:
        result = await self.session.execute(select(User).where(User.is_admin.is_(True)).order_by(User.updated_at.desc()))
        return list(result.scalars().all())

    async def count_all(self) -> int:
        return int(await self.session.scalar(select(func.count()).select_from(User)) or 0)

    async def count_non_admins(self) -> int:
        return int(await self.session.scalar(select(func.count()).select_from(User).where(User.is_admin.is_(False))) or 0)
