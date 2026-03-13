from fastapi import APIRouter, Depends, Header, HTTPException, Request
from aiogram import Bot, Dispatcher
from aiogram.types import Update

from app.core.config import get_settings

router = APIRouter()
settings = get_settings()


def get_bot_and_dp(request: Request) -> tuple[Bot, Dispatcher]:
    return request.app.state.bot, request.app.state.dp


@router.post("/webhook/telegram/{secret}")
async def telegram_webhook(
    secret: str,
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict[str, bool]:
    if secret != settings.webhook_secret:
        raise HTTPException(status_code=403, detail="Invalid path secret")
    if x_telegram_bot_api_secret_token and x_telegram_bot_api_secret_token != settings.webhook_secret:
        raise HTTPException(status_code=403, detail="Invalid telegram secret")

    bot, dp = get_bot_and_dp(request)
    payload = await request.json()
    update = Update.model_validate(payload)
    await dp.feed_update(bot, update)
    return {"ok": True}
