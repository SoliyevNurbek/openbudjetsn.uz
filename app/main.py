import argparse
import asyncio
import logging
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher
from fastapi import FastAPI
from sqlalchemy import text

from app.bot.middlewares.rate_limit import RateLimitMiddleware
from app.bot.router import get_root_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.models import Base
from app.db.session import engine
from app.scheduler.runner import create_scheduler
from app.web.healthcheck import router as health_router
from app.web.webhook import router as webhook_router

logger = logging.getLogger(__name__)
settings = get_settings()


async def create_bot_and_dp() -> tuple[Bot, Dispatcher]:
    bot = Bot(settings.bot_token)
    dp = Dispatcher()
    dp.update.middleware(RateLimitMiddleware())
    dp.include_router(get_root_router())
    return bot, dp


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(text("SELECT 1"))


async def run_polling() -> None:
    setup_logging(settings.log_level)
    await init_db()

    bot, dp = await create_bot_and_dp()
    scheduler = create_scheduler(bot)
    scheduler.start()

    await bot.delete_webhook(drop_pending_updates=False)

    try:
        logger.info("Bot polling rejimida ishga tushdi")
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.log_level)

    bot, dp = await create_bot_and_dp()
    app.state.bot = bot
    app.state.dp = dp

    await init_db()
    scheduler = create_scheduler(bot)
    scheduler.start()

    try:
        if settings.webhook_base_url:
            webhook_url = f"{settings.webhook_base_url}/webhook/telegram/{settings.webhook_secret}"
            await bot.set_webhook(webhook_url, secret_token=settings.webhook_secret)
            logger.info("Webhook set to %s", webhook_url)

        yield
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


app = FastAPI(title="OpenBudget Bot", lifespan=lifespan)
app.include_router(health_router)
app.include_router(webhook_router)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--polling", action="store_true")
    args = parser.parse_args()

    if args.polling:
        asyncio.run(run_polling())
    else:
        raise SystemExit(
            "Polling uchun: python -m app.main --polling\n"
            "Webhook uchun: uvicorn app.main:app --reload"
        )


if __name__ == "__main__":
    main()