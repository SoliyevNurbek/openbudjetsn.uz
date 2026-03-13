import logging
from typing import Any

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class OpenBudgetApiClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def _post(self, method: str, data: dict[str, Any]) -> dict[str, Any]:
        if not self.settings.openbudget_api_base_url:
            logger.warning("OPENBUDGET_API_BASE_URL is empty; using offline stub response for %s", method)
            return {"code": 503, "data": {"detail": "External API base URL not configured"}}

        headers = {
            "REMOTE_ADDR": self.settings.openbudget_outbound_ip,
            "HTTP_X_FORWARDED_FOR": self.settings.openbudget_outbound_ip,
            "HTTP_X_REAL_IP": self.settings.openbudget_outbound_ip,
        }

        normalized_method = method.strip("/")
        api_base_url = self.settings.openbudget_api_base_url
        post_params = {"method": normalized_method}
        get_params = {"method": normalized_method, **data}
        timeout = httpx.Timeout(self.settings.openbudget_api_timeout)

        async with httpx.AsyncClient(timeout=timeout, verify=False) as client:
            try:
                response = await client.post(api_base_url, params=post_params, data=data, headers={**headers, "Accept": "application/json"})

                if response.status_code == 405:
                    logger.info("OpenBudget API POST 405 received; retrying with GET for %s", normalized_method)
                    response = await client.get(api_base_url, params=get_params, headers={**headers, "Accept": "application/json"})

                try:
                    payload = response.json()
                except ValueError:
                    body = response.text or ""
                    if "<html" in body.lower() or "<doctype" in body.lower():
                        logger.warning("OpenBudget API returned HTML body for %s: %s", normalized_method, body[:512])
                        return {"code": 502, "data": {"detail": "OpenBudget responded with HTML page instead of JSON."}}
                    payload = {"detail": body}

                if response.status_code == 200 and isinstance(payload, dict) and "detail" in payload and isinstance(payload.get("detail"), str) and payload.get("detail").startswith("OpenBudget"):
                    # preserve text but convert to explicit service error
                    return {"code": 502, "data": payload}

                return {"code": response.status_code, "data": payload}
            except Exception as exc:  # noqa: BLE001
                logger.exception("OpenBudget API error on %s", method)
                return {"code": 500, "data": {"detail": str(exc)}}

    async def validate_phone(self, phone: str, application: str) -> dict[str, Any]:
        return await self._post("user/validate_phone/", {"phone": phone, "application": application})

    async def verify_otp(self, phone: str, token: str, otp: str, application: str) -> dict[str, Any]:
        return await self._post("user/verify_otp/", {"phone": phone, "token": token, "code": otp, "application": application})

    async def submit_vote(self, phone: str, token: str, project_id: str, application: str) -> dict[str, Any]:
        return await self._post(
            "vote/create/",
            {"phone": phone, "token": token, "project_id": project_id, "application": application},
        )

    async def check_vote_status(self, external_vote_id: str) -> dict[str, Any]:
        return await self._post("vote/status/", {"vote_id": external_vote_id})
