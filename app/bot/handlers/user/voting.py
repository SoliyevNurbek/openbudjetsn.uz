from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.keyboards.reply import admin_menu, back_menu, user_menu, request_phone_menu
from app.bot.states.common import UserFlow
from app.core.config import get_settings, is_owner
from app.db.session import SessionLocal
from app.services.users.service import UserService
from app.services.voting.service import VotingService
from app.utils.phone import clear_phone, validate_phone


def is_admin_user(user_id: int) -> bool:
    return is_owner(user_id)


router = Router()  


@router.message(F.text == "Ovoz berish")
async def start_voting(message: Message, state: FSMContext):
    ...


@router.message(F.text == "Ovoz berish")
async def start_voting(message: Message, state: FSMContext):
    await state.set_state(UserFlow.waiting_for_phone)
    await message.answer(
        "Telefon raqamingizni yuboring (kontaktni yuborish yoki raqamni yozish).",
        reply_markup=request_phone_menu(),
    )



@router.message(F.contact)
async def phone_from_contact(message: Message, state: FSMContext):
    phone = clear_phone(message.contact.phone_number)
    await _process_phone(message, state, phone)


MENU_KEYS = {
    "📱 Telefon raqamni yuborish",
    "💳 Hisobim",
    "💸 Pul yechib olish",
    "👥 Referal",
    "🗳 Ovozlar",
    "📨 Murojaatlar",
    "📝 Matn",
    "🆔 Loyiha",
    "💰 Ovoz narxi",
    "👥 Referal narxi",
    "📣 Bildirishnoma",
    "⚙️ Holat",
    "📊 Excel",
    "🧹 Tozalash",
    "👤 Foydalanuvchilar",
    "🛡 Adminlar",
    "⬅️ Orqaga",
    "❌ Bekor qilish",
    "/start",
    "/asosiy",
}


@router.message(UserFlow.waiting_for_phone, ~F.text.in_(MENU_KEYS))
async def phone_from_text(message: Message, state: FSMContext):
    phone = clear_phone(message.text or "")
    await _process_phone(message, state, phone)


async def _process_phone(message: Message, state: FSMContext, phone: str):
    if len(phone) == 9:
        phone = "998" + phone
    if not validate_phone(phone):
        await message.answer("⚠️ Telefon format noto'g'ri. Namuna: 919992543")
        return

    async with SessionLocal() as session:
        await UserService(session).ensure_user(message.from_user)
        service = VotingService(session)
        ok, text = await service.validate_phone(message.from_user.id, phone)
        await session.commit()

    if not ok:
        await message.answer(text, reply_markup=user_menu())
        return

    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton(text="Ha", callback_data="vote_ha"),
        InlineKeyboardButton(text="Yo'q", callback_data="vote_yoq"),
    )
    await message.answer(
        "✅ Telefon tasdiqlandi. Ovoz berishni davom ettirasizmi?",
        reply_markup=keyboard,
    )
    await state.set_state(UserFlow.waiting_for_vote_confirmation)


@router.callback_query(F.data == "vote_ha")
async def vote_yes(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await state.set_state(UserFlow.waiting_for_otp)
    await callback_query.message.answer("SMS kodni kiriting (OTP):", reply_markup=back_menu())


@router.callback_query(F.data == "vote_yoq")
async def vote_no(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await state.clear()
    menu = admin_menu() if is_admin_user(callback_query.from_user.id) else user_menu()
    await callback_query.message.answer("Ovoz berish bekor qilindi.", reply_markup=menu)


@router.message(UserFlow.waiting_for_otp, F.text == "❌ Bekor qilish")
@router.message(F.text == "⬅️ Orqaga")
async def cancel_action(message: Message, state: FSMContext):
    await state.clear()
    menu = admin_menu() if is_admin_user(message.from_user.id) else user_menu()
    await message.answer("Asosiy menyu", reply_markup=menu)


@router.message(UserFlow.waiting_for_otp)
async def receive_otp(message: Message, state: FSMContext):
    otp = (message.text or "").strip()
    if not otp.isdigit() or len(otp) < 4:
        await message.answer("⚠️ SMS kodni to'g'ri kiriting")
        return

    async with SessionLocal() as session:
        service = VotingService(session)
        ok, text = await service.verify_otp_and_vote(message.from_user.id, otp)
        await session.commit()

    await message.answer(text, reply_markup=user_menu())
    if ok:
        await state.clear()
