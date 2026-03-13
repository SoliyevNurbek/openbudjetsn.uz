from aiogram import Router

from app.bot.handlers.user import start, voting, account
from app.bot.handlers.admin import menu, settings


def get_root_router() -> Router:
    router = Router()
    router.include_router(start.router)
    router.include_router(voting.router)
    router.include_router(account.router)
    router.include_router(menu.router)
    router.include_router(settings.router)
    return router
