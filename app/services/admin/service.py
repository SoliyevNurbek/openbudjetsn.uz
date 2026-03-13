from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.users import UserRepository
from app.db.repositories.votes import VoteRepository
from app.db.repositories.withdrawals import WithdrawalRepository


class AdminService:
    def __init__(self, session: AsyncSession) -> None:
        self.users = UserRepository(session)
        self.votes = VoteRepository(session)
        self.withdrawals = WithdrawalRepository(session)

    async def stats_text(self) -> str:
        total_users = await self.users.count_non_admins()
        total_votes = await self.votes.count_all()
        total_requests = await self.withdrawals.count_all()
        return (
            f"📊 Statistika\n\n"
            f"Foydalanuvchilar: {total_users}\n"
            f"Ovozlar: {total_votes}\n"
            f"So'rovlar: {total_requests}"
        )
