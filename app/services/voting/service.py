import json
import logging
import time

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.repositories.users import UserRepository
from app.db.repositories.votes import VoteRepository
from app.services.parser_or_api.openbudget_api import OpenBudgetApiClient

logger = logging.getLogger(__name__)


class VotingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.votes = VoteRepository(session)
        self.api = OpenBudgetApiClient()
        self.settings = get_settings()

    async def validate_phone(self, chat_id: int, phone: str) -> tuple[bool, str]:
        user = await self.users.get(chat_id)
        if await self.votes.phone_exists(phone):
            return False, "⚠️ Bu raqam avval ovoz berish uchun ishlatilgan"

        data = await self.api.validate_phone(phone, application=str(chat_id))
        if data["code"] == 200 and data["data"].get("token"):
            user.phone = phone
            user.external_token = data["data"]["token"]
            user.token_expire_at = str(int(time.time()))
            user.last_message = "validateotp"
            return True, "⏳ Iltimos sms orqali yuborilgan kodni kiriting"

        detail = data["data"].get("detail", "")
        if data["code"] == 400 and detail == "This number was used to vote":
            return False, "⚠️ Bu raqam avval ovoz berish uchun ishlatilgan"

        if data["code"] == 404:
            return False, "⚠️ OpenBudget serverida endpoint topilmadi. Iltimos, admin bilan bog'laning."

        if data["code"] == 502:
            return False, "⚠️ OpenBudget xizmatidan noto‘g‘ri javob olindi. Iltimos birozdan so‘ng qayta urinib ko‘ring."

        if data["code"] == 503:
            return False, "⚠️ OpenBudget xizmatida ortiqcha yuklama. Keyinroq urinib ko'ring."

        return False, f"⚠️ OpenBudget xatosi ({data['code']}): {detail or 'No details'}"

    async def verify_otp_and_vote(self, chat_id: int, otp: str) -> tuple[bool, str]:
        user = await self.users.get(chat_id)
        if not user or not user.phone or not user.external_token:
            return False, "Avval telefon raqam yuboring"

        otp_result = await self.api.verify_otp(user.phone, user.external_token, otp, application=str(chat_id))
        if otp_result["code"] == 502:
            return False, "⚠️ OpenBudget serveridan noto‘g‘ri formatda javob keldi. Iltimos keyinroq urinib ko‘ring."
        if otp_result["code"] not in (200, 201):
            return False, otp_result["data"].get("detail", "SMS kod noto'g'ri yoki muddati tugagan")

        vote_result = await self.api.submit_vote(
            phone=user.phone,
            token=user.external_token,
            project_id=self.settings.project_id,
            application=str(chat_id),
        )
        if vote_result["code"] == 502:
            return False, "⚠️ OpenBudget serveridan noto‘g‘ri formatda javob keldi. Iltimos keyinroq urinib ko‘ring."
        if vote_result["code"] not in (200, 201):
            return False, vote_result["data"].get("detail", "Ovoz yuborishda xatolik yuz berdi")

        external_vote_id = str(vote_result["data"].get("vote_id", ""))
        await self.votes.create(
            chat_id=chat_id,
            phone=user.phone,
            project_id=self.settings.project_id,
            status="success" if external_vote_id else "pending",
            external_vote_id=external_vote_id or None,
            external_payload=json.dumps(vote_result["data"], ensure_ascii=False),
            paid_amount=self.settings.vote_payment,
        )
        user.balance += self.settings.vote_payment
        user.votes_count += 1
        user.last_message = "/start"
        return True, "✅ Ovoz muvaffaqiyatli yuborildi"

    async def refresh_pending_vote_statuses(self) -> int:
        updated = 0
        for vote in await self.votes.pending():
            if not vote.external_vote_id:
                continue
            result = await self.api.check_vote_status(vote.external_vote_id)
            status = str(result["data"].get("status", "")).lower()
            if result["code"] == 200 and status:
                vote.status = status
                updated += 1
        return updated
