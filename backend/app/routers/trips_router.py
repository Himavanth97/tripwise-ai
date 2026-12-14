import secrets
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_optional_user
from app.database import get_db
from app.models import ItineraryItem, Trip, User
from app.schemas import TripOut, TripPlanRequest, TripSummaryOut, TripUpdateRequest
from app.services.budget_service import calculate_india_budget_inr, select_hotel_tier_for_budget
from app.services.geocoder import geocode_india_place
from app.services.places_service import discover_places_for_destination
from app.services.recommender import rank_attractions_tfidf, rank_hotels_tfidf, rank_restaurants_tfidf
from app.services.routing_service import build_optimized_itinerary

router = APIRouter(prefix="/api/trips", tags=["Trips & Itinerary"])


def _sync_itinerary_items(db: Session, trip: Trip, itinerary_data: list) -> None:
    db.query(ItineraryItem).filter(ItineraryItem.trip_id == trip.id).delete()
    for day in itinerary_data:
        day_num = day.get("day_number", 1)
        for stop in day.get("stops", []):
            db.add(
                ItineraryItem(
                    trip_id=trip.id,
                    day_number=day_num,
                    slot=stop.get("slot", "Morning"),
                    stop_order=stop.get("stop_order", 1),
                    place_id=stop.get("place_id", ""),
                    place_name=stop.get("name", ""),
                    category=stop.get("category", "Attraction"),
                    lat=stop.get("lat", 0.0),
                    lon=stop.get("lon", 0.0),
                    estimated_cost_inr=stop.get("entry_fee_inr", 0),
                    duration_mins=stop.get("avg_visit_mins", 90),
                    travel_distance_km=stop.get("travel_from_prev_km", 0.0),
                    travel_time_mins=stop.get("travel_from_prev_mins", 0.0),
                    is_indoor=bool(stop.get("is_indoor", False)),
                    notes=stop.get("notes", ""),
                )
            )


@router.post("/plan", response_model=TripOut, status_code=status.HTTP_201_CREATED)
async def plan_india_trip(
    payload: TripPlanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    # 1. Geocode origin & destination within India
    try:
        origin_geo = await geocode_india_place(payload.origin_city)
        dest_geo = await geocode_india_place(payload.destination)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # 2. Discover attractions, hotels, and restaurants via Overpass + curated India data
    raw_attractions, raw_hotels, raw_restaurants = await discover_places_for_destination(
        dest_geo["name"], dest_geo["lat"], dest_geo["lon"]
    )

    # 3. Rank via Scikit-learn TF-IDF + Cosine Similarity
    per_person_day = payload.budget_inr / max(1, payload.travellers * payload.duration_days)
    preferred_tier = select_hotel_tier_for_budget(
        payload.budget_inr, payload.travellers, payload.duration_days
    )

    ranked_attractions = rank_attractions_tfidf(
        raw_attractions,
        list(payload.interests),
        payload.travel_style,
        per_person_day,
    )
    ranked_hotels = rank_hotels_tfidf(raw_hotels, preferred_tier, payload.travel_style)
    ranked_restaurants = rank_restaurants_tfidf(
        raw_restaurants, payload.dietary_preference, per_person_day
    )

    # 4. Optimize day-wise itinerary & OSRM road route
    itinerary_days = await build_optimized_itinerary(
        ranked_attractions, payload.duration_days, dest_geo["name"]
    )

    # 5. Calculate INR budget breakdown & cheaper alternatives
    budget_breakdown = calculate_india_budget_inr(
        origin_lat=origin_geo["lat"],
        origin_lon=origin_geo["lon"],
        dest_lat=dest_geo["lat"],
        dest_lon=dest_geo["lon"],
        origin_city=origin_geo["name"],
        destination=dest_geo["name"],
        duration_days=payload.duration_days,
        travellers=payload.travellers,
        user_budget_inr=payload.budget_inr,
        travel_style=payload.travel_style,
        dietary_preference=payload.dietary_preference,
        hotels=ranked_hotels,
        restaurants=ranked_restaurants,
        itinerary_days=itinerary_days,
    )

    # 6. Persist trip (supports both logged-in users and instant shareable anonymous previews)
    share_slug = secrets.token_urlsafe(6).replace("_", "").replace("-", "")[:10].lower()
    trip_title = (
        payload.title.strip()
        if payload.title and payload.title.strip()
        else f"{payload.duration_days}-Day {dest_geo['name']} {payload.travel_style} Trip"
    )

    trip = Trip(
        user_id=current_user.id if current_user else None,
        share_slug=share_slug,
        title=trip_title,
        origin_city=origin_geo["name"],
        destination=dest_geo["name"],
        destination_state=dest_geo.get("state", "India"),
        destination_lat=dest_geo["lat"],
        destination_lon=dest_geo["lon"],
        start_date=payload.start_date,
        duration_days=payload.duration_days,
        budget_inr=payload.budget_inr,
        travellers=payload.travellers,
        travel_style=payload.travel_style,
        dietary_preference=payload.dietary_preference,
        interests=list(payload.interests),
        places_data=ranked_attractions,
        hotels_data=ranked_hotels,
        restaurants_data=ranked_restaurants,
        itinerary_data=itinerary_days,
        budget_breakdown=budget_breakdown,
        is_public=True,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)

    _sync_itinerary_items(db, trip, itinerary_days)
    db.commit()
    db.refresh(trip)

    return TripOut.model_validate(trip)


@router.get("", response_model=List[TripSummaryOut])
def list_my_trips(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trips = (
        db.query(Trip)
        .filter(Trip.user_id == current_user.id)
        .order_by(Trip.created_at.desc())
        .all()
    )
    return [
        TripSummaryOut(
            id=t.id,
            share_slug=t.share_slug,
            title=t.title,
            origin_city=t.origin_city,
            destination=t.destination,
            destination_state=t.destination_state,
            start_date=t.start_date,
            duration_days=t.duration_days,
            budget_inr=t.budget_inr,
            travellers=t.travellers,
            travel_style=t.travel_style,
            dietary_preference=t.dietary_preference,
            estimated_total_inr=(t.budget_breakdown or {}).get("estimated_total_inr", t.budget_inr),
            is_public=t.is_public,
            created_at=t.created_at,
        )
        for t in trips
    ]


@router.get("/public/{share_slug}", response_model=TripOut)
def get_public_trip(share_slug: str, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.share_slug == share_slug).first()
    if not trip or not trip.is_public:
        raise HTTPException(status_code=404, detail="Shared trip not found or is private.")
    return TripOut.model_validate(trip)


@router.get("/{trip_id}", response_model=TripOut)
def get_trip_by_id(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    if not trip.is_public and (not current_user or trip.user_id != current_user.id):
        raise HTTPException(status_code=403, detail="You do not have access to this private trip.")
    return TripOut.model_validate(trip)


@router.post("/{trip_id}/claim", response_model=TripOut)
def claim_guest_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Attach an anonymously generated trip to the newly logged-in user's account."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    if trip.user_id is None:
        trip.user_id = current_user.id
        db.commit()
        db.refresh(trip)
    elif trip.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Trip belongs to another user.")
    return TripOut.model_validate(trip)


@router.patch("/{trip_id}", response_model=TripOut)
def update_trip(
    trip_id: int,
    payload: TripUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    if trip.user_id is not None and trip.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the trip owner can edit this trip.")

    if trip.user_id is None:
        trip.user_id = current_user.id

    if payload.title is not None:
        trip.title = payload.title.strip()
    if payload.is_public is not None:
        trip.is_public = payload.is_public
    if payload.budget_inr is not None:
        trip.budget_inr = payload.budget_inr
        bd = dict(trip.budget_breakdown or {})
        est = bd.get("estimated_total_inr", 0)
        bd["user_budget_inr"] = payload.budget_inr
        bd["is_over_budget"] = est > payload.budget_inr
        bd["difference_inr"] = payload.budget_inr - est
        trip.budget_breakdown = bd
    if payload.itinerary_data is not None:
        trip.itinerary_data = payload.itinerary_data
        _sync_itinerary_items(db, trip, payload.itinerary_data)

    db.commit()
    db.refresh(trip)
    return TripOut.model_validate(trip)


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    if trip.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the owner can delete this trip.")
    db.delete(trip)
    db.commit()
    return None
