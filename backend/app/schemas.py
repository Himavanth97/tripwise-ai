from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


TravelStyle = Literal["Solo", "Family", "Friends", "Couple"]
DietaryPreference = Literal["Veg", "Non-Veg", "Jain"]
InterestTag = Literal[
    "Heritage",
    "Nature",
    "Spirituality",
    "Adventure",
    "Beaches",
    "Food",
    "Shopping",
]


# --- Auth Schemas ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    default_dietary: DietaryPreference = "Veg"
    default_travel_style: TravelStyle = "Couple"


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    default_dietary: str
    default_travel_style: str
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Place / Hotel / Restaurant Schemas ---
class PlaceItem(BaseModel):
    id: str
    name: str
    category: str
    interests: List[str] = Field(default_factory=list)
    description: str
    lat: float
    lon: float
    entry_fee_inr: int = 0
    avg_visit_mins: int = 90
    is_indoor: bool = False
    opening_hours: str = "Not listed in OpenStreetMap"
    rating: Optional[float] = None
    match_score: float = 0.0
    match_reasons: List[str] = Field(default_factory=list)
    source: str = "OpenStreetMap"


class HotelItem(BaseModel):
    id: str
    name: str
    tier: Literal["Budget", "Mid-Range", "Luxury"]
    price_per_night_inr: int
    lat: float
    lon: float
    distance_to_center_km: float
    rating: Optional[float] = None
    amenities: List[str] = Field(default_factory=list)
    match_score: float = 0.0
    source: str = "OpenStreetMap"
    price_note: str = "Estimated India tier tariff"


class RestaurantItem(BaseModel):
    id: str
    name: str
    cuisine: str
    dietary_tags: List[str] = Field(default_factory=list)
    avg_meal_cost_inr: int
    lat: float
    lon: float
    distance_to_center_km: float
    rating: Optional[float] = None
    opening_hours: str = "Not listed in OpenStreetMap"
    match_score: float = 0.0
    source: str = "OpenStreetMap"


# --- Itinerary & Routing Schemas ---
class ItineraryStop(BaseModel):
    stop_order: int
    slot: Literal["Morning", "Afternoon", "Evening"]
    place_id: str
    name: str
    category: str
    lat: float
    lon: float
    entry_fee_inr: int
    avg_visit_mins: int
    is_indoor: bool
    opening_hours: str
    travel_from_prev_km: float = 0.0
    travel_from_prev_mins: float = 0.0
    match_score: float = 0.0
    notes: str = ""


class DayPlan(BaseModel):
    day_number: int
    theme: str
    total_distance_km: float
    total_travel_mins: float
    estimated_day_entry_inr: int
    stops: List[ItineraryStop]
    route_geometry: List[List[float]] = Field(default_factory=list)  # [[lat, lon], ...]


# --- Budget Schemas ---
class BudgetAlternative(BaseModel):
    category: str
    suggestion: str
    potential_savings_inr: int


class BudgetBreakdown(BaseModel):
    currency: str = "INR"
    user_budget_inr: int
    estimated_total_inr: int
    intercity_transport_inr: int
    intercity_mode_note: str
    local_transport_inr: int
    stay_inr: int
    recommended_hotel_tier: str
    food_inr: int
    activities_inr: int
    is_over_budget: bool
    difference_inr: int  # positive = under budget buffer, negative = over budget deficit
    per_person_inr: int
    cheaper_alternatives: List[BudgetAlternative] = Field(default_factory=list)


# --- Trip Request & Response ---
class TripPlanRequest(BaseModel):
    origin_city: str = Field(..., min_length=2, max_length=120)
    destination: str = Field(..., min_length=2, max_length=120)
    start_date: Optional[date] = None
    duration_days: int = Field(..., ge=1, le=14)
    budget_inr: int = Field(..., ge=1500, le=5000000)
    travellers: int = Field(..., ge=1, le=20)
    travel_style: TravelStyle = "Couple"
    interests: List[InterestTag] = Field(default_factory=lambda: ["Heritage", "Nature", "Food"])
    dietary_preference: DietaryPreference = "Veg"
    title: Optional[str] = None
    save_trip: bool = True


class TripUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=200)
    is_public: Optional[bool] = None
    budget_inr: Optional[int] = Field(None, ge=1500, le=5000000)
    itinerary_data: Optional[List[Dict[str, Any]]] = None


class TripOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    share_slug: str
    title: str
    origin_city: str
    destination: str
    destination_state: Optional[str] = None
    destination_lat: float
    destination_lon: float
    start_date: Optional[date] = None
    duration_days: int
    budget_inr: int
    travellers: int
    travel_style: str
    dietary_preference: str
    interests: List[str]
    places_data: List[PlaceItem]
    hotels_data: List[HotelItem]
    restaurants_data: List[RestaurantItem]
    itinerary_data: List[DayPlan]
    budget_breakdown: BudgetBreakdown
    is_public: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TripSummaryOut(BaseModel):
    id: int
    share_slug: str
    title: str
    origin_city: str
    destination: str
    destination_state: Optional[str] = None
    start_date: Optional[date] = None
    duration_days: int
    budget_inr: int
    travellers: int
    travel_style: str
    dietary_preference: str
    estimated_total_inr: int
    is_public: bool
    created_at: Optional[datetime] = None


# --- Assistant Chat Schemas ---
class AssistantChatRequest(BaseModel):
    trip_id: Optional[int] = None
    share_slug: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=1200)


class AssistantReference(BaseModel):
    place_id: str
    name: str
    kind: Literal["attraction", "hotel", "restaurant"]
    lat: float
    lon: float
    day_number: Optional[int] = None


class AssistantChatResponse(BaseModel):
    reply: str
    provider: str
    grounded: bool = True
    references: List[AssistantReference] = Field(default_factory=list)
