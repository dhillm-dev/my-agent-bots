import pytest
from src.providers import pplx_finance as p


@pytest.mark.asyncio
async def test_score():
    if not p.API_KEY:
        pytest.skip("PPLX key not set; skipping live API call")
    r = await p.score_tradability("BTC/USDT")
    assert "score" in r