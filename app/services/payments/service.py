from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.repositories.withdrawals import WithdrawalRepository
from app.db.repositories.users import UserRepository


class PaymentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.withdrawals = WithdrawalRepository(session)
        self.settings = get_settings()

    async def request_withdrawal(self, chat_id: int, message: str) -> tuple[bool, str]:
        user = await self.users.get(chat_id)
        if not user:
            return False, "Foydalanuvchi topilmadi"
        if user.balance < self.settings.min_withdraw_amount:
            return False, f"Minimal yechish summasi {self.settings.min_withdraw_amount}"
        await self.withdrawals.create(chat_id=chat_id, amount=user.balance, message=message)
        return True, "✅ So'rovingiz qabul qilindi"

    async def approve_withdrawal(self, request_id: int) -> bool:
        obj = await self.session.get(__import__("app.db.models", fromlist=["WithdrawalRequest"]).WithdrawalRequest, request_id)
        if not obj or obj.status != "pending":
            return False
        user = await self.users.get(obj.chat_id)
        if not user:
            return False
        user.balance = max(0, user.balance - obj.amount)
        obj.status = "approved"
        return True
