from aiogram import Bot


class ReferralService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def notify_referrer(self, referrer_id: int) -> None:
        await self.bot.send_message(referrer_id, "ℹ️ Sizda yangi referal mavjud")
