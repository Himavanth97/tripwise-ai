import math
from typing import Any, Dict, Optional
import httpx

from app.config import get_settings
from app.data.india_knowledge import find_curated_city

settings = get_settings()

# Simple in-process cache to stay polite to Nominatim's 1 req/sec policy
_GEOCODE_CACHE: Dict[str, Dict[str, Any]] = {}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


async def geocode_india_place(query: str) -> Dict[str, Any]:
    """Resolve an Indian city, hill station, beach, or state via Nominatim (with curated fallback)."""
    cleaned = (query or "").strip()
    cache_key = cleaned.lower()
    if cache_key in _GEOCODE_CACHE:
        return _GEOCODE_CACHE[cache_key]

    curated = find_curated_city(cleaned)

    # Attempt live Nominatim lookup first for exact regional state & bounding info
    try:
        async with httpx.AsyncClient(timeout=settings.EXTERNAL_HTTP_TIMEOUT) as client:
            resp = await client.get(
                f"{settings.NOMINATIM_URL}/search",
                params={
                    "q": f"{cleaned}, India",
                    "format": "jsonv2",
                    "countrycodes": "in",
                    "addressdetails": 1,
                    "limit": 3,
                },
                headers={"User-Agent": "TripWiseAI/1.0 (India Travel Planner)"},
            )
            if resp.status_code == 200:
                results = resp.json()
                if results:
                    top = results[0]
                    addr = top.get("address", {})
                    state = addr.get("state") or addr.get("state_district") or (curated["state"] if curated else "India")
                    resolved_name = (
                        addr.get("city")
                        or addr.get("town")
                        or addr.get("village")
                        or addr.get("county")
                        or top.get("name")
                        or cleaned
                    )
                    data = {
                        "name": curated["name"] if curated else resolved_name,
                        "state": state,
                        "lat": float(top["lat"]),
                        "lon": float(top["lon"]),
                        "display_name": top.get("display_name", f"{cleaned}, India"),
                        "source": "Nominatim OpenStreetMap",
                    }
                    _GEOCODE_CACHE[cache_key] = data
                    return data
    except Exception:
        pass

    if curated:
        data = {
            "name": curated["name"],
            "state": curated["state"],
            "lat": curated["lat"],
            "lon": curated["lon"],
            "display_name": f"{curated['name']}, {curated['state']}, India",
            "source": "TripWise Curated India Gazetteer",
        }
        _GEOCODE_CACHE[cache_key] = data
        return data

    # Deterministic fallback around central India if completely offline & unknown town
    raise ValueError(f"Could not resolve '{cleaned}' in India. Try adding the state name (e.g. 'Coorg, Karnataka').")
