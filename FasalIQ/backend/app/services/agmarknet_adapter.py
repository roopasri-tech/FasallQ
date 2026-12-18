"""Adapter blueprint for integrating verified AGMARKNET / data.gov.in market feeds.

When an official API key is configured in AGMARKNET_API_KEY, this module can fetch
and normalize live commodity price records into FasalIQ's MarketPrice schema.
By default, FasalIQ uses clearly-labeled SAMPLE_DEMO_DATA and never misrepresents
sample records as live market prices.
"""

from datetime import datetime
from typing import Dict, List
import httpx

from app.core.config import settings


def is_agmarknet_configured() -> bool:
    return bool(settings.AGMARKNET_API_KEY.strip())


async def fetch_agmarknet_records(commodity: str, state: str = "", limit: int = 50) -> List[Dict]:
    """Fetch normalized records from data.gov.in AGMARKNET API if configured."""
    if not is_agmarknet_configured():
        return []

    url = f"https://api.data.gov.in/resource/{settings.AGMARKNET_RESOURCE_ID}"
    params = {
        "api-key": settings.AGMARKNET_API_KEY,
        "format": "json",
        "limit": limit,
        "filters[commodity]": commodity,
    }
    if state:
        params["filters[state]"] = state

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()

    normalized = []
    for row in payload.get("records", []):
        try:
            arrival_dt = datetime.strptime(row.get("arrival_date", ""), "%d/%m/%Y").date()
            normalized.append(
                {
                    "crop_name": row.get("commodity", commodity),
                    "market_name": row.get("market", "Unknown Mandi"),
                    "district": row.get("district", ""),
                    "state": row.get("state", state),
                    "price_date": arrival_dt.isoformat(),
                    "min_price_inr": float(row.get("min_price", 0)),
                    "max_price_inr": float(row.get("max_price", 0)),
                    "modal_price_inr": float(row.get("modal_price", 0)),
                    "data_source": "AGMARKNET_LIVE_API",
                }
            )
        except (ValueError, TypeError):
            continue
    return normalized
