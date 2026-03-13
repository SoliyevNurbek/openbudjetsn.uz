from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from app.bot.keyboards.reply import admin_menu, back_menu, user_menu
from app.bot.states.common import UserFlow
from app.core.config import get_settings, is_owner
from app.db.session import SessionLocal
from app.db.repositories.votes import VoteRepository
from app.db.repositories.withdrawals import WithdrawalRepository
from app.services.payments.service import PaymentService
from app.services.telegram.renderers import user_profile_text
from app.services.users.service import UserService


def is_valid_card_number(value: str) -> bool:
    cleaned = ''.join(ch for ch in value if ch.isdigit())
    return len(cleaned) in (16, 18, 19) and cleaned.isdigit()


def is_admin_user(user_id: int) -> bool:
    return is_owner(user_id)

router = Router()


@router.message(F.text == "💳 Hisobim")
async def my_account(message: Message):
    async with SessionLocal() as session:
        user = await UserService(session).ensure_user(message.from_user)
        votes = await VoteRepository(session).count_by_chat(message.from_user.id)
        votes_pending = await VoteRepository(session).count_by_status(message.from_user.id, "pending")
        votes_accept = await VoteRepository(session).count_by_status(message.from_user.id, "success")
        votes_rejected = await VoteRepository(session).count_by_status(message.from_user.id, "rejected")

        withdraw_sum = await WithdrawalRepository(session).sum_by_chat(message.from_user.id, "approved")
        withdraw_pending = await WithdrawalRepository(session).sum_by_chat(message.from_user.id, "pending")

        await session.commit()

    text = (
        f"👤 Shaxsiy kabinet\n\n"
        f"💰 Moliya ma'lumotlar:\n"
        f"- Taklif qilingan odamlar soni: {user.referrals_count}\n"
        f"- Mavjud balans: {user.balance} {get_settings().payment_currency}\n"
        f"- Jami yechib olingan: {withdraw_sum} {get_settings().payment_currency}\n"
        f"- Kutilayotgan to'lovlar: {withdraw_pending} {get_settings().payment_currency}\n\n"
        f"📊 Ovozlar:\n"
        f"- Kutilayotgan ovozlar: {votes_pending} ta\n"
        f"- Qabul qilingan ovozlar: {votes_accept} ta\n"
        f"- Rad etilgan ovozlar: {votes_rejected} ta\n"
        f"- Jami ovozlar: {votes} ta\n"
    )

    await message.answer(text, reply_markup=admin_menu() if is_admin_user(message.from_user.id) else user_menu())


@router.message(F.text == "👥 Referal")
async def referral(message: Message):
    bot_info = await message.bot.get_me()
    refer_code = f"ref_{message.from_user.id}"
    link = f"https://t.me/{bot_info.username}?start={refer_code}"

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton(text="Nusxa olish", callback_data="referal_copy"),
        InlineKeyboardButton(text="Yuborish", callback_data="referal_send"),
    )

    await message.answer(
        f"Referal havolangiz:\n{link}\n\n"
        f"Har bir taklif qilingan do'stingiz uchun {get_settings().referral_payment} {get_settings().payment_currency} olasiz",
        reply_markup=keyboard,
    )


@router.callback_query(F.data == "referal_copy")
async def referal_copy(callback_query: CallbackQuery):
    bot_info = await callback_query.bot.get_me()
    refer_code = f"ref_{callback_query.from_user.id}"
    link = f"https://t.me/{bot_info.username}?start={refer_code}"
    await callback_query.answer("Havola nusxalandi. Yo‘lingizni yuboring", show_alert=True)
    await callback_query.message.answer(f"Nusxa olindi: {link}")


@router.callback_query(F.data == "referal_send")
async def referal_send(callback_query: CallbackQuery):
    bot_info = await callback_query.bot.get_me()
    refer_code = f"ref_{callback_query.from_user.id}"
    link = f"https://t.me/{bot_info.username}?start={refer_code}"
    await callback_query.answer("Havolani yuborish uchun do‘stlaringizga o‘tkazing", show_alert=True)
    await callback_query.message.answer(f"Do‘stlaringizga yuboring: {link}")


@router.message(F.text == "💸 Pul yechib olish")
async def ask_withdraw_message(message: Message, state: FSMContext):
    await state.set_state(UserFlow.waiting_for_withdraw_message)
    await message.answer(
        "To'lov uchun karta raqamingizni kiriting (16/18/19 raqam, faqat raqamlar):",
        reply_markup=back_menu(),
    )


@router.message(UserFlow.waiting_for_withdraw_message)
async def create_withdraw_request(message: Message, state: FSMContext):
    card = (message.text or "").strip()
    if not is_valid_card_number(card):
        await message.answer("⚠️ Iltimos, faqat 16/18/19 raqamli karta raqamini kiriting (faqat raqamlar, bo'sh joylar yengillashtirish uchun).")
        return

    async with SessionLocal() as session:
        ok, text = await PaymentService(session).request_withdrawal(message.from_user.id, card)
        await session.commit()

    await message.answer(text, reply_markup=admin_menu() if is_admin_user(message.from_user.id) else user_menu())
    await state.clear()
