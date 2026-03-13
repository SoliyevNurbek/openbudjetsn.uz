from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: str = Field(alias="BOT_TOKEN")
    webhook_secret: str = Field(alias="WEBHOOK_SECRET")
    webhook_base_url: str = Field(alias="WEBHOOK_BASE_URL", default="")
    app_host: str = Field(alias="APP_HOST", default="0.0.0.0")
    app_port: int = Field(alias="APP_PORT", default=8080)
    log_level: str = Field(alias="LOG_LEVEL", default="INFO")

    database_url: str = Field(alias="DATABASE_URL", default="sqlite+aiosqlite:///./openbudget.db")
    # OWNER_IDS expects comma-separated Telegram IDs in .env, e.g. OWNER_IDS=5815225140,123456789
    # Adminni JSON/DB deb o‘zgartirishga hojat yo‘q, shu env orqali boshqariladi.
    owner_ids_raw: str | list[int] = Field(alias="OWNER_IDS", default="")

    openbudget_api_base_url: str = Field(alias="OPENBUDGET_API_BASE_URL", default="")

    @property
    def owner_ids(self) -> List[int]:
        return self.parse_owner_ids(self.owner_ids_raw)

    openbudget_api_timeout: int = Field(alias="OPENBUDGET_API_TIMEOUT", default=15)
    openbudget_outbound_ip: str = Field(alias="OPENBUDGET_OUTBOUND_IP", default="37.110.212.137")

    project_id: str = Field(alias="PROJECT_ID", default="")
    project_description: str = Field(alias="PROJECT_DESCRIPTION", default="OpenBudget loyihasi uchun ovoz yig'uvchi bot")
    vote_payment: int = Field(alias="VOTE_PAYMENT", default=0)
    referral_payment: int = Field(alias="REFERRAL_PAYMENT", default=0)
    notifications_enabled: bool = Field(alias="NOTIFICATIONS_ENABLED", default=True)

    min_withdraw_amount: int = Field(alias="MIN_WITHDRAW_AMOUNT", default=1000)
    phone_regex: str = Field(alias="PHONE_REGEX", default=r"^998(90|91|93|94|95|97|98|99|33|88)[0-9]{7}$")
    rate_limit_per_minute: int = Field(alias="RATE_LIMIT_PER_MINUTE", default=25)
    sms_retry_ttl_seconds: int = Field(alias="SMS_RETRY_TTL_SECONDS", default=120)
    payment_currency: str = Field(alias="PAYMENT_CURRENCY", default="UZS")

    @field_validator("owner_ids_raw", mode="before")
    @classmethod
    def parse_owner_ids(cls, value):
        if value in (None, "", []):
            return []
        if isinstance(value, list):
            return [int(v) for v in value]
        return [int(v.strip()) for v in str(value).split(",") if v.strip()]


def get_settings() -> Settings:
    return Settings()


def is_owner(user_id: int) -> bool:
    """Check if user is an owner/admin based only on OWNER_IDS config."""
    return bool(user_id and user_id in get_settings().owner_ids)

