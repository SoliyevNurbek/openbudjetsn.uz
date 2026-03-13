from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.repositories.users import UserRepository


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def ensure_user(self, tg_user) -> object:
        settings = get_settings()
        user = await self.repo.get_or_create(
            tg_user.id,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name,
            username=tg_user.username,
            is_admin=tg_user.id in settings.owner_ids,
        )
        user.first_name = tg_user.first_name
        user.last_name = tg_user.last_name
        user.username = tg_user.username
        return user

    async def apply_referral(self, invited_user_id: int, referrer_id: int) -> bool:
        if invited_user_id == referrer_id:
            return False
        invited = await self.repo.get(invited_user_id)
        referrer = await self.repo.get(referrer_id)
        if not invited or not referrer or invited.referred_by:
            return False
        invited.referred_by = referrer_id
        referrer.balance += self.settings.referral_payment
        referrer.referrals_count += 1
        return True
