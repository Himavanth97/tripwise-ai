import math
from typing import Any, Dict, List

from app.services.geocoder import haversine_km


def select_hotel_tier_for_budget(user_budget_inr: int, travellers: int, duration_days: int) -> str:
    per_person_per_day = user_budget_inr / max(1, travellers * duration_days)
    if per_person_per_day < 2600:
        return "Budget"
    if per_person_per_day < 6500:
        return "Mid-Range"
    return "Luxury"


def calculate_india_budget_inr(
    origin_lat: float,
    origin_lon: float,
    dest_lat: float,
    dest_lon: float,
    origin_city: str,
    destination: str,
    duration_days: int,
    travellers: int,
    user_budget_inr: int,
    travel_style: str,
    dietary_preference: str,
    hotels: List[Dict[str, Any]],
    restaurants: List[Dict[str, Any]],
    itinerary_days: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Estimate full Indian trip budget in INR and detect/resolve over-budget plans."""
    # 1. Intercity Transport (round trip estimate per traveller)
    intercity_km = haversine_km(origin_lat, origin_lon, dest_lat, dest_lon)
    per_person_day = user_budget_inr / max(1, travellers * duration_days)

    if intercity_km < 30:
        intercity_per_person = 300
        mode_note = f"Local metro / cab within {destination}"
    elif intercity_km <= 250:
        if per_person_day >= 5500:
            intercity_per_person = int(intercity_km * 12)  # Round-trip private cab split or executive chair car
            mode_note = f"AC Chair Car / Highway Cab ({round(intercity_km)} km each way)"
        else:
            intercity_per_person = max(450, int(intercity_km * 3.8))
            mode_note = f"Intercity AC Bus / Express Train ({round(intercity_km)} km each way)"
    elif intercity_km <= 850:
        if per_person_day >= 6500:
            intercity_per_person = 6800
            mode_note = f"Economy Flight or 2AC Train ({round(intercity_km)} km corridor)"
        else:
            intercity_per_person = 2200 if intercity_km > 500 else 1500
            mode_note = f"Indian Railways 3AC / Sleeper Round Trip ({round(intercity_km)} km)"
    else:
        if per_person_day >= 3800:
            intercity_per_person = 8800
            mode_note = f"Round-trip Economy Domestic Flight ({round(intercity_km)} km)"
        else:
            intercity_per_person = 3400
            mode_note = f"Superfast / Rajdhani 3AC Rail Round Trip ({round(intercity_km)} km)"

    intercity_total = intercity_per_person * travellers

    # 2. Local Transport (Auto / Metro / Cab for daily sightseeing)
    total_routed_km = sum(d.get("total_distance_km", 0.0) for d in itinerary_days)
    # Typical Indian auto/cab is ~₹18–25/km + base pickup charges per day
    cab_per_day = 1400 if travel_style == "Family" or travellers >= 4 else 850
    local_transport_total = int(max(duration_days * 450, total_routed_km * 24 + duration_days * (cab_per_day * 0.55)))

    # 3. Stay (rooms = ceil(travellers / 2), nights = max(1, duration_days - 1))
    nights = max(1, duration_days - 1) if duration_days > 1 else 1
    rooms = math.ceil(travellers / 2)
    preferred_tier = select_hotel_tier_for_budget(user_budget_inr, travellers, duration_days)

    tier_hotels = [h for h in hotels if h.get("tier") == preferred_tier]
    chosen_hotel = tier_hotels[0] if tier_hotels else (hotels[0] if hotels else None)
    nightly_rate = int(chosen_hotel["price_per_night_inr"]) if chosen_hotel else (
        1150 if preferred_tier == "Budget" else 3600 if preferred_tier == "Mid-Range" else 11000
    )
    stay_total = nightly_rate * rooms * nights

    # 4. Food (2.5 meals/day across dietary-matched restaurants)
    diet_matched = [r for r in restaurants if dietary_preference in r.get("dietary_tags", [])]
    sample_restaurants = diet_matched or restaurants
    avg_meal = (
        sum(r.get("avg_meal_cost_inr", 320) for r in sample_restaurants) / max(1, len(sample_restaurants))
        if sample_restaurants
        else 320
    )
    # Clamp slightly by tier so Luxury trips reflect higher dining spend and Budget reflects thalis/street food
    if preferred_tier == "Budget":
        avg_meal = min(avg_meal, 260)
    elif preferred_tier == "Mid-Range":
        avg_meal = min(max(avg_meal, 280), 480)
    food_total = int(round(avg_meal * 2.5 * travellers * duration_days))

    # 5. Entry Tickets / Activities
    entry_per_person = sum(d.get("estimated_day_entry_inr", 0) for d in itinerary_days)
    activities_total = int(entry_per_person * travellers)

    estimated_total = intercity_total + local_transport_total + stay_total + food_total + activities_total
    difference = user_budget_inr - estimated_total
    is_over_budget = estimated_total > user_budget_inr

    # 6. Actionable Cheaper Alternatives if over budget
    alternatives: List[Dict[str, Any]] = []
    if is_over_budget:
        budget_hotels = [h for h in hotels if h.get("tier") == "Budget"]
        cheapest_rate = min((h["price_per_night_inr"] for h in budget_hotels), default=1050)
        if stay_total > cheapest_rate * rooms * nights:
            savings = stay_total - (cheapest_rate * rooms * nights)
            hotel_name = budget_hotels[0]["name"] if budget_hotels else "Budget Hostel / Homestay"
            alternatives.append({
                "category": "Stay",
                "suggestion": f"Switch accommodation to {hotel_name} (~₹{cheapest_rate:,}/night) instead of {preferred_tier}.",
                "potential_savings_inr": int(savings),
            })

        if intercity_km > 300 and intercity_per_person > 3500:
            rail_cost = 2400 * travellers
            if intercity_total > rail_cost:
                alternatives.append({
                    "category": "Intercity Transport",
                    "suggestion": f"Take an overnight Indian Railways 3AC train between {origin_city} and {destination} instead of flying.",
                    "potential_savings_inr": int(intercity_total - rail_cost),
                })

        if food_total > 220 * 2.5 * travellers * duration_days:
            budget_food = int(200 * 2.5 * travellers * duration_days)
            alternatives.append({
                "category": "Food",
                "suggestion": f"Prefer local {dietary_preference} thali eateries & tiffin centres (~₹200/meal).",
                "potential_savings_inr": int(food_total - budget_food),
            })

        if local_transport_total > duration_days * 500:
            shared_local = duration_days * 450
            alternatives.append({
                "category": "Local Transport",
                "suggestion": "Use city metro, shared autos, or rented scooters instead of full-day private cabs.",
                "potential_savings_inr": int(local_transport_total - shared_local),
            })

    return {
        "currency": "INR",
        "user_budget_inr": int(user_budget_inr),
        "estimated_total_inr": int(estimated_total),
        "intercity_transport_inr": int(intercity_total),
        "intercity_mode_note": mode_note,
        "local_transport_inr": int(local_transport_total),
        "stay_inr": int(stay_total),
        "recommended_hotel_tier": preferred_tier,
        "food_inr": int(food_total),
        "activities_inr": int(activities_total),
        "is_over_budget": is_over_budget,
        "difference_inr": int(difference),
        "per_person_inr": int(round(estimated_total / max(1, travellers))),
        "cheaper_alternatives": alternatives,
    }
