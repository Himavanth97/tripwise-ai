from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    default_dietary = Column(String(32), default="Veg")
    default_travel_style = Column(String(32), default="Couple")
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    trips = relationship("Trip", back_populates="owner")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    share_slug = Column(String(32), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    origin_city = Column(String(120), nullable=False)
    destination = Column(String(120), nullable=False, index=True)
    destination_state = Column(String(120), nullable=True)
    destination_lat = Column(Float, nullable=False)
    destination_lon = Column(Float, nullable=False)
    start_date = Column(Date, nullable=True)
    duration_days = Column(Integer, nullable=False)
    budget_inr = Column(Integer, nullable=False)
    travellers = Column(Integer, nullable=False, default=2)
    travel_style = Column(String(32), nullable=False)
    dietary_preference = Column(String(32), nullable=False)
    interests = Column(JSON, nullable=False, default=list)

    places_data = Column(JSON, nullable=False, default=list)
    hotels_data = Column(JSON, nullable=False, default=list)
    restaurants_data = Column(JSON, nullable=False, default=list)
    itinerary_data = Column(JSON, nullable=False, default=list)
    budget_breakdown = Column(JSON, nullable=False, default=dict)

    is_public = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="trips")
    items = relationship("ItineraryItem", back_populates="trip", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="trip", cascade="all, delete-orphan")


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number = Column(Integer, nullable=False)
    slot = Column(String(24), nullable=False)  # Morning | Afternoon | Evening
    stop_order = Column(Integer, nullable=False)
    place_id = Column(String(80), nullable=False)
    place_name = Column(String(200), nullable=False)
    category = Column(String(80), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    estimated_cost_inr = Column(Integer, nullable=False, default=0)
    duration_mins = Column(Integer, nullable=False, default=90)
    travel_distance_km = Column(Float, nullable=False, default=0.0)
    travel_time_mins = Column(Float, nullable=False, default=0.0)
    is_indoor = Column(Boolean, nullable=False, default=False)
    notes = Column(Text, nullable=True)

    trip = relationship("Trip", back_populates="items")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    referenced_place_ids = Column(JSON, nullable=True, default=list)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())

    trip = relationship("Trip", back_populates="chat_messages")
