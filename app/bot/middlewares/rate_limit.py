from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.core.config import get_settings
from app.core.security import SimpleRateLimiter


rate_limiter = SimpleRateLimiter(get_settings().rate_limit_per_minute)


class RateLimitMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user and not rate_limiter.allow(user.id):
            target = getattr(event, "message", None) or event
            if hasattr(target, "answer"):
                await target.answer("⏳ Juda ko'p so'rov yuboryapsiz. Biroz kutib turing.")
            return None
        return await handler(event, data)
