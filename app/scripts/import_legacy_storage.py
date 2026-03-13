import argparse
import json
from pathlib import Path

from app.core.logging import setup_logging
from app.db.models import Base, User, Vote, WithdrawalRequest, Notification, AppSetting
from app.db.session import engine, SessionLocal


async def import_all(base_dir: str) -> None:
    base = Path(base_dir)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        data_dir = base / "data"
        if data_dir.exists():
            mapping = {
                "description.dat": "project_description",
                "porjectid.dat": "project_id",
                "vote_payment.dat": "vote_payment",
                "ref_payment.dat": "referral_payment",
                "status.dat": "notifications_enabled",
                "token.dat": "bot_token_legacy",
                "owners.dat": "owners_legacy",
            }
            for file_name, key in mapping.items():
                p = data_dir / file_name
                if p.exists():
                    session.add(AppSetting(key=key, value=p.read_text(encoding="utf-8").strip()))

        for p in (base / "users").glob("*.json"):
            payload = json.loads(p.read_text(encoding="utf-8"))
            session.add(
                User(
                    id=int(p.stem),
                    first_name=payload.get("first_name"),
                    last_name=payload.get("last_name"),
                    username=payload.get("username"),
                    phone=payload.get("phone"),
                    balance=int(payload.get("balance", 0) or 0),
                    votes_count=int(payload.get("votes", 0) or 0),
                    referrals_count=int(payload.get("referals", 0) or 0),
                    last_message=payload.get("lastmessage"),
                    last_section=payload.get("lastsection"),
                    external_token=payload.get("token"),
                    token_expire_at=str(payload.get("token_expire") or ""),
                )
            )

        for p in (base / "votes").glob("*.json"):
            payload = json.loads(p.read_text(encoding="utf-8"))
            session.add(
                Vote(
                    chat_id=int(payload["chat_id"]),
                    phone=payload.get("phone", ""),
                    project_id=payload.get("project_id"),
                    status=payload.get("status", "success"),
                    external_vote_id=payload.get("vote_id"),
                    external_payload=json.dumps(payload, ensure_ascii=False),
                    paid_amount=0,
                )
            )

        for p in (base / "requests").glob("*.json"):
            payload = json.loads(p.read_text(encoding="utf-8"))
            session.add(
                WithdrawalRequest(
                    chat_id=int(payload["chat_id"]),
                    amount=int(payload.get("amount", 0)),
                    message=payload.get("text", ""),
                    status=payload.get("status", "pending"),
                )
            )

        for p in (base / "notifications").glob("*.json"):
            payload = json.loads(p.read_text(encoding="utf-8"))
            session.add(Notification(text=payload.get("text", ""), status=payload.get("status", "queued")))

        for p in (base / "referals").glob("*"):
            if p.is_file() and p.read_text(encoding="utf-8").strip().isdigit():
                invited = await session.get(User, int(p.name))
                if invited:
                    invited.referred_by = int(p.read_text(encoding="utf-8").strip())

        await session.commit()


if __name__ == "__main__":
    import asyncio

    setup_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", required=True)
    args = parser.parse_args()
    asyncio.run(import_all(args.base_dir))
