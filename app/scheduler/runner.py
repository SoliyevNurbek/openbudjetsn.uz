from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot

from app.scheduler.jobs import process_notifications, refresh_pending_votes


def create_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(process_notifications, "interval", seconds=20, args=[bot], id="notifications")
    scheduler.add_job(refresh_pending_votes, "interval", minutes=1, id="pending-votes")
    return scheduler
