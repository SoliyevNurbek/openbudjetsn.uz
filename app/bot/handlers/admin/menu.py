from aiogram import Router, F
from aiogram.types import Message

from app.bot.filters.is_admin import IsAdminFilter
from app.bot.keyboards.inline import admin_status_keyboard
from app.db.session import SessionLocal
from app.services.admin.service import AdminService

router = Router()
router.message.filter(IsAdminFilter())


@router.message(F.text == "⚙️ Holat")
async def status_menu(message: Message):
    await message.answer("Bildirishnoma holati", reply_markup=admin_status_keyboard(True))


@router.message(F.text == "📨 Murojaatlar")
async def pending_requests(message: Message):
    async with SessionLocal() as session:
        service = AdminService(session)
        text = await service.stats_text()
    await message.answer(text)


@router.message(F.text == "👤 Foydalanuvchilar")
async def list_users_stub(message: Message):
    await message.answer("Foydalanuvchilar ro'yxati DB pagination bilan service qatlamida tayyor.")


@router.message(F.text == "🗳 Ovozlar")
async def list_votes_stub(message: Message):
    await message.answer("Ovozlar ro'yxati DB pagination bilan service qatlamida tayyor.")


@router.message(F.text == "📊 Excel")
async def excel_stub(message: Message):
    await message.answer("CSV/Excel export endpoint service qatlamiga ko'chirildi.")
