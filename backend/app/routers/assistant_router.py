from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ChatMessage, Trip
from app.schemas import AssistantChatRequest, AssistantChatResponse, AssistantReference
from app.services.assistant_service import generate_grounded_chat_reply

router = APIRouter(prefix="/api/assistant", tags=["AI Travel Assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
async def chat_with_assistant(
    payload: AssistantChatRequest,
    db: Session = Depends(get_db),
):
    trip = None
    if payload.trip_id:
        trip = db.query(Trip).filter(Trip.id == payload.trip_id).first()
    elif payload.share_slug:
        trip = db.query(Trip).filter(Trip.share_slug == payload.share_slug).first()

    if not trip:
        raise HTTPException(status_code=404, detail="Active trip context not found.")

    trip_dict = {
        "origin_city": trip.origin_city,
        "destination": trip.destination,
        "duration_days": trip.duration_days,
        "travellers": trip.travellers,
        "travel_style": trip.travel_style,
        "dietary_preference": trip.dietary_preference,
        "interests": trip.interests,
        "places_data": trip.places_data,
        "hotels_data": trip.hotels_data,
        "restaurants_data": trip.restaurants_data,
        "itinerary_data": trip.itinerary_data,
        "budget_breakdown": trip.budget_breakdown,
    }

    reply, provider, refs = await generate_grounded_chat_reply(payload.message, trip_dict)

    # Persist conversation turn
    db.add(ChatMessage(trip_id=trip.id, role="user", content=payload.message, referenced_place_ids=[]))
    db.add(
        ChatMessage(
            trip_id=trip.id,
            role="assistant",
            content=reply,
            referenced_place_ids=[r["place_id"] for r in refs],
        )
    )
    db.commit()

    return AssistantChatResponse(
        reply=reply,
        provider=provider,
        grounded=True,
        references=[AssistantReference(**r) for r in refs],
    )
