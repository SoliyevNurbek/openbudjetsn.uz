from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def admin_status_keyboard(enabled: bool) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"Yoqish {'✅' if enabled else ''}", callback_data="status:on"),
                InlineKeyboardButton(text="Tekshirish", callback_data="status:check"),
                InlineKeyboardButton(text=f"O'chirish {'✅' if not enabled else ''}", callback_data="status:off"),
            ]
        ]
    )
