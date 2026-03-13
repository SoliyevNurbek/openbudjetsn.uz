import logging

from aiogram import Bot

from app.db.session import SessionLocal
from app.services.notifications.service import NotificationService
from app.services.voting.service import VotingService

logger = logging.getLogger(__name__)


async def process_notifications(bot: Bot) -> None:
    async with SessionLocal() as session:
        sent = await NotificationService(session, bot).process_one_batch()
        await session.commit()
        if sent:
            logger.info("Notification batch sent: %s", sent)


async def refresh_pending_votes() -> None:
    async with SessionLocal() as session:
        updated = await VotingService(session).refresh_pending_vote_statuses()
        await session.commit()
        if updated:
            logger.info("Updated pending votes: %s", updated)
