import pytest
import respx
from httpx import Response

from app.services.parser_or_api.openbudget_api import OpenBudgetApiClient


@pytest.mark.asyncio
async def test_validate_phone_stub_when_url_missing(monkeypatch):
    monkeypatch.delenv("OPENBUDGET_API_BASE_URL", raising=False)
    client = OpenBudgetApiClient()
    result = await client.validate_phone("998901234567", "1")
    assert "code" in result


@pytest.mark.asyncio
async def test_http_call(monkeypatch):
    monkeypatch.setenv("OPENBUDGET_API_BASE_URL", "https://example.com/opb.php")
    client = OpenBudgetApiClient()
    with respx.mock(assert_all_called=False) as mock:
        mock.post("https://example.com/opb.php?method=user/validate_phone").respond(
            200, json={"token": "abc"}
        )
        result = await client.validate_phone("998901234567", "1")
        assert result["code"] == 200


@pytest.mark.asyncio
async def test_http_call_fallback_get_on_405(monkeypatch):
    monkeypatch.setenv("OPENBUDGET_API_BASE_URL", "https://example.com/opb.php")
    client = OpenBudgetApiClient()
    with respx.mock(assert_all_called=False) as mock:
        mock.post("https://example.com/opb.php?method=user/validate_phone").respond(405)
        mock.get("https://example.com/opb.php?method=user/validate_phone&phone=998901234567&application=1").respond(200, json={"token": "abc"})

        result = await client.validate_phone("998901234567", "1")
        assert result["code"] == 200
        assert result["data"] == {"token": "abc"}
