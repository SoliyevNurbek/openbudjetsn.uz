from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def user_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Ovoz berish")],
            [KeyboardButton(text="💳 Hisobim"), KeyboardButton(text="💸 Pul yechib olish")],
            [KeyboardButton(text="👥 Referal")],
        ],
        resize_keyboard=True,
    )


def request_phone_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
            [KeyboardButton(text="⬅️ Orqaga")],
        ],
        resize_keyboard=True,
    )


def admin_menu() -> ReplyKeyboardMarkup:
    rows = [
        ["🗳 Ovozlar", "📨 Murojaatlar"],
        ["📝 Matn", "🆔 Loyiha"],
        ["💰 Ovoz narxi", "👥 Referal narxi"],
        ["📣 Bildirishnoma", "⚙️ Holat"],
        ["📊 Excel", "🧹 Tozalash"],
        ["👤 Foydalanuvchilar", "🛡 Adminlar"],
    ]
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=label) for label in row] for row in rows],
        resize_keyboard=True,
    )


def back_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="⬅️ Orqaga")]], resize_keyboard=True)
