from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.keyboards.reply import admin_menu, user_menu
from app.bot.states.common import UserFlow
from app.core.config import get_settings, is_owner
from app.db.session import SessionLocal
from app.services.referrals.service import ReferralService
from app.services.users.service import UserService


def is_admin_user(user) -> bool:
    # owner_ids config is the single source of truth for admin access
    return bool(user and is_owner(user.id))

router = Router()


@router.message(CommandStart())
async def start_command(message: Message, state: FSMContext, bot):
    settings = get_settings()
    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.ensure_user(message.from_user)

        parts = (message.text or "").split(maxsplit=1)
        if len(parts) == 2 and parts[1].isdigit():
            referrer_id = int(parts[1])
            applied = await user_service.apply_referral(user.id, referrer_id)
            if applied:
                referral_service = ReferralService(bot)
                await referral_service.notify_referrer(referrer_id)

        await session.commit()

        await state.clear()
        if is_admin_user(user):
            text = "Admin panelga xush kelibsiz. Iltimos, pastdagi variantlardan birini tanlang."
            keyboard = admin_menu()
        else:
            text = f"{settings.project_description}\n\nOvoz berish uchun 'Ovoz berish' tugmasini bosing."
            keyboard = user_menu()

        await message.answer(text, reply_markup=keyboard)


@router.message(F.text == "/asosiy")
async def home_alias(message: Message, state: FSMContext):
    await state.clear()
    await start_command(message, state, message.bot)
