from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from app.core.config import is_owner


class IsAdminFilter(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user = event.from_user
        return bool(user and is_owner(user.id))
