from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AppSetting


class SettingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, key: str, default: str | None = None) -> str | None:
        obj = await self.session.get(AppSetting, key)
        return obj.value if obj else default

    async def set(self, key: str, value: str) -> None:
        obj = await self.session.get(AppSetting, key)
        if not obj:
            obj = AppSetting(key=key, value=value)
            self.session.add(obj)
        else:
            obj.value = value
        await self.session.flush()
