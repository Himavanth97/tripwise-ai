from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.data.india_knowledge import INDIA_CITIES
from app.services.geocoder import geocode_india_place
from app.services.places_service import discover_places_for_destination

router = APIRouter(prefix="/api/places", tags=["Places & Geocoding"])


@router.get("/cities")
def list_indian_cities(q: Optional[str] = Query(None, description="Optional prefix or substring filter")):
    if not q or not q.strip():
        return {"cities": INDIA_CITIES}
    term = q.strip().lower()
    matches = [
        c for c in INDIA_CITIES
        if term in c["name"].lower() or term in c["state"].lower()
    ]
    return {"cities": matches}


@router.get("/geocode")
async def geocode_city(q: str = Query(..., min_length=2)):
    try:
        return await geocode_india_place(q)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/discover")
async def discover_places(destination: str = Query(..., min_length=2)):
    try:
        geo = await geocode_india_place(destination)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    attractions, hotels, restaurants = await discover_places_for_destination(
        geo["name"], geo["lat"], geo["lon"]
    )
    return {
        "destination": geo,
        "attractions": attractions,
        "hotels": hotels,
        "restaurants": restaurants,
    }
