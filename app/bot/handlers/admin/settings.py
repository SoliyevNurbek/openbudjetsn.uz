from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from app.bot.filters.is_admin import IsAdminFilter
from app.bot.keyboards.reply import back_menu, admin_menu
from app.bot.states.common import AdminFlow
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.db.repositories.settings import SettingRepository
from app.services.notifications.service import NotificationService

router = Router()
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


@router.message(F.text == "📣 Bildirishnoma")
async def ask_broadcast(message: Message, state: FSMContext):
    await state.set_state(AdminFlow.waiting_for_broadcast_text)
    await message.answer("Foydalanuvchilarga yuboriladigan xabarni kiriting", reply_markup=back_menu())


@router.message(AdminFlow.waiting_for_broadcast_text)
async def save_broadcast(message: Message, state: FSMContext):
    if len(message.text or "") < 10:
        await message.answer("Kechirasiz, matn 10 belgidan kam bo'lmasligi lozim.")
        return
    async with SessionLocal() as session:
        service = NotificationService(session, message.bot)
        await service.enqueue(message.text or "")
        await session.commit()
    await state.clear()
    await message.answer("✅ Bildirishnoma yuborish jarayoni boshlandi", reply_markup=admin_menu())


@router.message(F.text == "🆔 Loyiha")
async def ask_project_id(message: Message, state: FSMContext):
    await state.set_state(AdminFlow.waiting_for_project_id)
    await message.answer("Yangi loyiha identifikatorini kiriting", reply_markup=back_menu())


@router.message(AdminFlow.waiting_for_project_id)
async def set_project_id(message: Message, state: FSMContext):
    async with SessionLocal() as session:
        await SettingRepository(session).set("project_id", message.text or "")
        await session.commit()
    await state.clear()
    await message.answer("✅ Loyiha ID yangilandi", reply_markup=admin_menu())


@router.message(F.text == "📝 Matn")
async def ask_description(message: Message, state: FSMContext):
    await state.set_state(AdminFlow.waiting_for_description)
    await message.answer("Yangi tavsif matnini kiriting", reply_markup=back_menu())


@router.message(AdminFlow.waiting_for_description)
async def set_description(message: Message, state: FSMContext):
    async with SessionLocal() as session:
        await SettingRepository(session).set("project_description", message.text or "")
        await session.commit()
    await state.clear()
    await message.answer("✅ Tavsif yangilandi", reply_markup=admin_menu())


@router.message(F.text == "💰 Ovoz narxi")
async def ask_vote_payment(message: Message, state: FSMContext):
    await state.set_state(AdminFlow.waiting_for_vote_payment)
    await message.answer("Har bir ovoz summasini kiriting", reply_markup=back_menu())


@router.message(AdminFlow.waiting_for_vote_payment)
async def set_vote_payment(message: Message, state: FSMContext):
    if not (message.text or "").isdigit():
        await message.answer("Faqat son kiriting")
        return
    async with SessionLocal() as session:
        await SettingRepository(session).set("vote_payment", message.text or "0")
        await session.commit()
    await state.clear()
    await message.answer("✅ Ovoz narxi yangilandi", reply_markup=admin_menu())


@router.message(F.text == "👥 Referal narxi")
async def ask_ref_payment(message: Message, state: FSMContext):
    await state.set_state(AdminFlow.waiting_for_referral_payment)
    await message.answer("Har bir referal summasini kiriting", reply_markup=back_menu())


@router.message(AdminFlow.waiting_for_referral_payment)
async def set_ref_payment(message: Message, state: FSMContext):
    if not (message.text or "").isdigit():
        await message.answer("Faqat son kiriting")
        return
    async with SessionLocal() as session:
        await SettingRepository(session).set("referral_payment", message.text or "0")
        await session.commit()
    await state.clear()
    await message.answer("✅ Referal narxi yangilandi", reply_markup=admin_menu())


@router.callback_query(F.data.startswith("status:"))
async def toggle_status(callback: CallbackQuery):
    action = callback.data.split(":", 1)[1]
    settings = get_settings()
    if action == "check":
        text = f"Joriy env status: {'on' if settings.notifications_enabled else 'off'}"
    else:
        text = f"Bildirishnoma holati {action}"
    await callback.message.answer(text)
    await callback.answer()
