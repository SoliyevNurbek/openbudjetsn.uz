import logging

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.notifications import NotificationRepository
from app.db.repositories.users import UserRepository

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, session: AsyncSession, bot: Bot) -> None:
        self.session = session
        self.repo = NotificationRepository(session)
        self.users = UserRepository(session)
        self.bot = bot

    async def enqueue(self, text: str) -> int:
        note = await self.repo.queue(text)
        return note.id

    async def process_one_batch(self, batch_size: int = 25) -> int:
        note = await self.repo.next_queued()
        if not note:
            return 0

        note.status = "processing"
        users = await self.users.list_non_admins()
        start_index = 0
        if note.cursor_user_id is not None:
            ids = [u.id for u in users]
            start_index = ids.index(note.cursor_user_id) + 1 if note.cursor_user_id in ids else 0

        sent = 0
        for user in users[start_index : start_index + batch_size]:
            try:
                await self.bot.send_message(user.id, note.text)
                note.cursor_user_id = user.id
                note.total_sent += 1
                sent += 1
            except Exception:  # noqa: BLE001
                logger.exception("Failed to send notification to %s", user.id)

        if start_index + batch_size >= len(users):
            note.status = "done"

        return sent
