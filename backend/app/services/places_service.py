import hashlib
from typing import Any, Dict, List, Tuple
import httpx

from app.config import get_settings
from app.data.india_knowledge import CURATED_DESTINATION_DATA
from app.services.geocoder import haversine_km

settings = get_settings()

_PLACES_CACHE: Dict[str, Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]] = {}


def _make_id(prefix: str, name: str, lat: float, lon: float) -> str:
    digest = hashlib.md5(f"{name.lower()}:{lat:.4f}:{lon:.4f}".encode("utf-8")).hexdigest()[:8]
    return f"{prefix}_{digest}"


def _classify_osm_attraction(tags: Dict[str, str], name: str) -> Tuple[str, List[str], bool, int, int]:
    """Map OSM tags into TripWise attraction category, interests, indoor flag, fee, and visit mins."""
    tourism = tags.get("tourism", "")
    historic = tags.get("historic", "")
    natural = tags.get("natural", "")
    amenity = tags.get("amenity", "")
    leisure = tags.get("leisure", "")
    shop = tags.get("shop", "")
    lower_name = name.lower()

    interests: List[str] = []
    is_indoor = False
    fee_inr = 0
    visit_mins = 90
    category = "Landmark"

    if tourism == "museum" or "museum" in lower_name:
        category = "Museum"
        interests.append("Heritage")
        is_indoor = True
        fee_inr = 50
        visit_mins = 105
    elif amenity == "place_of_worship" or any(k in lower_name for k in ["temple", "mandir", "church", "mosque", "masjid", "gurudwara", "ashram", "monastery"]):
        category = "Spiritual Site"
        interests.extend(["Spirituality", "Heritage"])
        is_indoor = True
        fee_inr = 0
        visit_mins = 60
    elif historic or any(k in lower_name for k in ["fort", "palace", "mahal", "tomb", "qila", "monument", "caves", "ruins"]):
        category = "Heritage Monument"
        interests.append("Heritage")
        is_indoor = "palace" in lower_name or "museum" in lower_name
        fee_inr = 40
        visit_mins = 110
    elif natural == "beach" or "beach" in lower_name:
        category = "Beach"
        interests.extend(["Beaches", "Nature"])
        is_indoor = False
        fee_inr = 0
        visit_mins = 120
    elif natural in {"peak", "waterfall", "cliff", "cave_entrance"} or tourism == "viewpoint" or any(k in lower_name for k in ["falls", "waterfall", "peak", "hill", "trek", "valley"]):
        category = "Scenic Viewpoint & Nature"
        interests.extend(["Nature", "Adventure"])
        is_indoor = False
        fee_inr = 20
        visit_mins = 105
    elif leisure in {"park", "garden", "nature_reserve"} or natural == "water" or any(k in lower_name for k in ["lake", "garden", "park", "zoo", "sanctuary"]):
        category = "Park & Nature"
        interests.append("Nature")
        is_indoor = False
        fee_inr = 30
        visit_mins = 90
    elif shop or amenity == "marketplace" or any(k in lower_name for k in ["bazaar", "market", "chowk", "haat"]):
        category = "Local Market"
        interests.extend(["Shopping", "Food"])
        is_indoor = False
        fee_inr = 0
        visit_mins = 90
    elif tourism == "theme_park":
        category = "Adventure & Leisure"
        interests.append("Adventure")
        is_indoor = False
        fee_inr = 400
        visit_mins = 150
    else:
        category = tourism.replace("_", " ").title() if tourism else "Attraction"
        interests.extend(["Heritage", "Nature"])
        fee_inr = 20

    if tags.get("fee") == "no":
        fee_inr = 0
    if tags.get("indoor") == "yes":
        is_indoor = True

    return category, list(dict.fromkeys(interests)), is_indoor, fee_inr, visit_mins


def _classify_osm_hotel(tags: Dict[str, str], name: str, center_lat: float, center_lon: float, lat: float, lon: float) -> Dict[str, Any]:
    tourism = tags.get("tourism", "hotel")
    stars_raw = tags.get("stars", "")
    lower_name = name.lower()

    stars = 0
    try:
        stars = int(str(stars_raw)[0])
    except Exception:
        stars = 0

    if tourism == "hostel" or any(k in lower_name for k in ["hostel", "zostel", "backpacker", "dharamshala", "lodge", "guest house"]):
        tier = "Budget"
        price = 1150
    elif stars >= 4 or tourism == "resort" or any(k in lower_name for k in ["taj", "oberoi", "marriott", "radisson", "hyatt", "itc", "palace", "leela", "resort"]):
        tier = "Luxury"
        price = 9800
    elif stars == 3 or any(k in lower_name for k in ["heritage", "boutique", "grand", "residency", "inn"]):
        tier = "Mid-Range"
        price = 3600
    else:
        tier = "Mid-Range"
        price = 3200

    amenities = ["Wi-Fi"]
    if tags.get("air_conditioning") == "yes" or tier != "Budget":
        amenities.append("AC")
    if tags.get("swimming_pool") == "yes" or tier == "Luxury":
        amenities.append("Pool")
    if tags.get("internet_access") == "wlan":
        amenities.append("High-Speed Wi-Fi")

    return {
        "id": _make_id("hot", name, lat, lon),
        "name": name,
        "tier": tier,
        "price_per_night_inr": price,
        "lat": lat,
        "lon": lon,
        "distance_to_center_km": haversine_km(center_lat, center_lon, lat, lon),
        "rating": None,
        "amenities": list(dict.fromkeys(amenities)),
        "source": "OpenStreetMap Overpass",
        "price_note": "Estimated India tier tariff (live rate not in OSM)",
    }


def _classify_osm_restaurant(tags: Dict[str, str], name: str, center_lat: float, center_lon: float, lat: float, lon: float) -> Dict[str, Any]:
    cuisine = tags.get("cuisine", "Indian Regional").replace(";", ", ").replace("_", " ").title()
    lower = f"{name} {cuisine}".lower()

    dietary_tags: List[str] = []
    if tags.get("diet:vegetarian") in {"yes", "only"} or any(k in lower for k in ["pure veg", "veg", "udupi", "bhojanalay", "misthan", "chaat", "dhaba", "sattvic", "saravana", "mtr"]):
        dietary_tags.append("Veg")
    if tags.get("diet:vegan") in {"yes", "only"} or "jain" in lower or "pure veg" in lower:
        dietary_tags.append("Jain")
    if tags.get("diet:vegetarian") != "only" and any(k in lower for k in ["biryani", "mughlai", "seafood", "tandoor", "grill", "chicken", "kebab", "non-veg"]):
        dietary_tags.append("Non-Veg")
    if not dietary_tags:
        # Most Indian restaurants serve vegetarian options; avoid tagging pure-veg as Non-Veg
        dietary_tags = ["Veg", "Non-Veg"]

    amenity = tags.get("amenity", "restaurant")
    avg_cost = 280 if amenity == "cafe" or "chaat" in lower or "tiffin" in lower else 420
    opening_hours = tags.get("opening_hours") or "Not listed in OpenStreetMap"

    return {
        "id": _make_id("res", name, lat, lon),
        "name": name,
        "cuisine": cuisine,
        "dietary_tags": list(dict.fromkeys(dietary_tags)),
        "avg_meal_cost_inr": avg_cost,
        "lat": lat,
        "lon": lon,
        "distance_to_center_km": haversine_km(center_lat, center_lon, lat, lon),
        "rating": None,
        "opening_hours": opening_hours,
        "source": "OpenStreetMap Overpass",
    }


async def _fetch_overpass(lat: float, lon: float, radius_m: int = 12000) -> List[Dict[str, Any]]:
    query = f"""
    [out:json][timeout:10];
    (
      node["tourism"~"attraction|museum|viewpoint|monument|theme_park|hotel|hostel|guest_house|resort"](around:{radius_m},{lat},{lon});
      way["tourism"~"attraction|museum|viewpoint|monument|hotel|resort"](around:{radius_m},{lat},{lon});
      node["historic"~"monument|fort|castle|palace|temple|ruins|memorial"](around:{radius_m},{lat},{lon});
      way["historic"~"monument|fort|castle|palace"](around:{radius_m},{lat},{lon});
      node["natural"~"beach|waterfall|peak"](around:{radius_m},{lat},{lon});
      node["amenity"~"place_of_worship|restaurant|cafe"](around:7000,{lat},{lon});
    );
    out center 120;
    """
    try:
        async with httpx.AsyncClient(timeout=settings.EXTERNAL_HTTP_TIMEOUT) as client:
            resp = await client.post(
                settings.OVERPASS_URL,
                data={"data": query},
                headers={"User-Agent": "TripWiseAI/1.0"},
            )
            if resp.status_code == 200:
                return resp.json().get("elements", [])
    except Exception:
        return []
    return []


def _synthesize_generic_india_places(city_name: str, lat: float, lon: float) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Generate geographically grounded fallback POIs if OSM Overpass is unavailable and city isn't in curated DB."""
    offsets = [
        (0.012, 0.010, f"{city_name} Heritage Fort & Museum", "Museum & Heritage", ["Heritage"], 40, 105, True),
        (-0.014, 0.016, f"{city_name} Central Temple Complex", "Spiritual Site", ["Spirituality", "Heritage"], 0, 75, True),
        (0.022, -0.014, f"{city_name} Botanical Garden & Lake", "Park & Nature", ["Nature"], 20, 90, False),
        (-0.018, -0.020, f"{city_name} Sunset Viewpoint Ridge", "Scenic Viewpoint", ["Nature", "Adventure"], 0, 90, False),
        (0.005, 0.004, f"{city_name} Old Bazaar & Handicrafts Lane", "Local Market", ["Shopping", "Food"], 0, 90, False),
        (-0.008, 0.022, f"{city_name} Cultural Art Gallery", "Cultural Centre", ["Heritage"], 30, 75, True),
    ]
    attractions = []
    for dlat, dlon, title, cat, ints, fee, mins, indoor in offsets:
        plat, plon = round(lat + dlat, 5), round(lon + dlon, 5)
        attractions.append({
            "id": _make_id("att", title, plat, plon),
            "name": title,
            "category": cat,
            "interests": ints,
            "description": f"Popular {cat.lower()} in {city_name} (regional fallback estimate when Overpass API is offline).",
            "lat": plat,
            "lon": plon,
            "entry_fee_inr": fee,
            "avg_visit_mins": mins,
            "is_indoor": indoor,
            "opening_hours": "Not listed (offline fallback)",
            "rating": None,
            "source": "TripWise Regional Estimator",
        })

    hotels = [
        {
            "id": _make_id("hot", f"{city_name} Backpacker Hostel", lat + 0.004, lon - 0.004),
            "name": f"{city_name} Backpacker Hostel",
            "tier": "Budget",
            "price_per_night_inr": 1100,
            "lat": round(lat + 0.004, 5),
            "lon": round(lon - 0.004, 5),
            "distance_to_center_km": 0.6,
            "rating": None,
            "amenities": ["Wi-Fi", "AC"],
            "source": "TripWise Regional Estimator",
            "price_note": "Estimated India tier tariff",
        },
        {
            "id": _make_id("hot", f"Hotel {city_name} Residency", lat - 0.003, lon + 0.005),
            "name": f"Hotel {city_name} Residency",
            "tier": "Mid-Range",
            "price_per_night_inr": 3400,
            "lat": round(lat - 0.003, 5),
            "lon": round(lon + 0.005, 5),
            "distance_to_center_km": 0.7,
            "rating": None,
            "amenities": ["Breakfast", "Wi-Fi", "AC"],
            "source": "TripWise Regional Estimator",
            "price_note": "Estimated India tier tariff",
        },
        {
            "id": _make_id("hot", f"{city_name} Heritage Palace Resort", lat + 0.015, lon + 0.012),
            "name": f"{city_name} Heritage Palace Resort",
            "tier": "Luxury",
            "price_per_night_inr": 9500,
            "lat": round(lat + 0.015, 5),
            "lon": round(lon + 0.012, 5),
            "distance_to_center_km": 2.1,
            "rating": None,
            "amenities": ["Pool", "Spa", "Breakfast"],
            "source": "TripWise Regional Estimator",
            "price_note": "Estimated India tier tariff",
        },
    ]

    restaurants = [
        {
            "id": _make_id("res", f"Annapurna Pure Veg Bhojanalaya", lat + 0.002, lon + 0.003),
            "name": f"Annapurna Pure Veg Bhojanalaya ({city_name})",
            "cuisine": "Indian Pure Veg & Thali",
            "dietary_tags": ["Veg", "Jain"],
            "avg_meal_cost_inr": 260,
            "lat": round(lat + 0.002, 5),
            "lon": round(lon + 0.003, 5),
            "distance_to_center_km": 0.4,
            "rating": None,
            "opening_hours": "Not listed (offline fallback)",
            "source": "TripWise Regional Estimator",
        },
        {
            "id": _make_id("res", f"{city_name} Spice Kitchen", lat - 0.005, lon - 0.002),
            "name": f"{city_name} Spice Kitchen",
            "cuisine": "Regional Indian & Tandoor",
            "dietary_tags": ["Veg", "Non-Veg"],
            "avg_meal_cost_inr": 480,
            "lat": round(lat - 0.005, 5),
            "lon": round(lon - 0.002, 5),
            "distance_to_center_km": 0.6,
            "rating": None,
            "opening_hours": "Not listed (offline fallback)",
            "source": "TripWise Regional Estimator",
        },
    ]
    return attractions, hotels, restaurants


async def discover_places_for_destination(
    destination_name: str,
    lat: float,
    lon: float,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Discover attractions, hotels, and restaurants via Overpass + curated India enrichment."""
    cache_key = f"{destination_name.lower()}:{lat:.2f}:{lon:.2f}"
    if cache_key in _PLACES_CACHE:
        return _PLACES_CACHE[cache_key]

    curated_key = destination_name.strip().lower()
    curated = CURATED_DESTINATION_DATA.get(curated_key)

    attractions: List[Dict[str, Any]] = []
    hotels: List[Dict[str, Any]] = []
    restaurants: List[Dict[str, Any]] = []
    seen_names = set()

    # 1. Seed with curated flagship entries if available (they have verified Indian INR fees & indoor/Jain metadata)
    if curated:
        for item in curated.get("attractions", []):
            key = item["name"].lower()
            seen_names.add(key)
            attractions.append({
                "id": _make_id("att", item["name"], item["lat"], item["lon"]),
                "name": item["name"],
                "category": item["category"],
                "interests": item["interests"],
                "description": item["description"],
                "lat": item["lat"],
                "lon": item["lon"],
                "entry_fee_inr": item["entry_fee_inr"],
                "avg_visit_mins": item["avg_visit_mins"],
                "is_indoor": item["is_indoor"],
                "opening_hours": item.get("opening_hours", "Typically 09:00–17:30 IST (verify locally)"),
                "rating": item.get("rating"),
                "source": "TripWise Curated India Dataset",
            })
        for h in curated.get("hotels", []):
            seen_names.add(h["name"].lower())
            hotels.append({
                "id": _make_id("hot", h["name"], h["lat"], h["lon"]),
                "name": h["name"],
                "tier": h["tier"],
                "price_per_night_inr": h["price_per_night_inr"],
                "lat": h["lat"],
                "lon": h["lon"],
                "distance_to_center_km": haversine_km(lat, lon, h["lat"], h["lon"]),
                "rating": h.get("rating"),
                "amenities": h.get("amenities", ["Wi-Fi"]),
                "source": "TripWise Curated India Dataset",
                "price_note": "Estimated India seasonal tariff",
            })
        for r in curated.get("restaurants", []):
            seen_names.add(r["name"].lower())
            restaurants.append({
                "id": _make_id("res", r["name"], r["lat"], r["lon"]),
                "name": r["name"],
                "cuisine": r["cuisine"],
                "dietary_tags": r["dietary_tags"],
                "avg_meal_cost_inr": r["avg_meal_cost_inr"],
                "lat": r["lat"],
                "lon": r["lon"],
                "distance_to_center_km": haversine_km(lat, lon, r["lat"], r["lon"]),
                "rating": r.get("rating"),
                "opening_hours": r.get("opening_hours", "Typically 11:00–22:30 IST (verify locally)"),
                "source": "TripWise Curated India Dataset",
            })

    # 2. Fetch live OpenStreetMap Overpass POIs around coordinates
    osm_elements = await _fetch_overpass(lat, lon)
    for el in osm_elements:
        tags = el.get("tags") or {}
        name = (tags.get("name:en") or tags.get("name") or "").strip()
        if not name or len(name) < 3:
            continue
        norm_name = name.lower()
        if norm_name in seen_names:
            continue

        el_lat = el.get("lat") or (el.get("center") or {}).get("lat")
        el_lon = el.get("lon") or (el.get("center") or {}).get("lon")
        if el_lat is None or el_lon is None:
            continue
        el_lat, el_lon = float(el_lat), float(el_lon)

        tourism = tags.get("tourism", "")
        amenity = tags.get("amenity", "")

        if tourism in {"hotel", "hostel", "guest_house", "resort"}:
            if len(hotels) < 12:
                seen_names.add(norm_name)
                hotels.append(_classify_osm_hotel(tags, name, lat, lon, el_lat, el_lon))
        elif amenity in {"restaurant", "cafe"}:
            if len(restaurants) < 14:
                seen_names.add(norm_name)
                restaurants.append(_classify_osm_restaurant(tags, name, lat, lon, el_lat, el_lon))
        else:
            if len(attractions) < 22:
                seen_names.add(norm_name)
                cat, ints, indoor, fee, mins = _classify_osm_attraction(tags, name)
                attractions.append({
                    "id": _make_id("att", name, el_lat, el_lon),
                    "name": name,
                    "category": cat,
                    "interests": ints,
                    "description": tags.get("description") or f"{cat} discovered via OpenStreetMap near {destination_name}.",
                    "lat": el_lat,
                    "lon": el_lon,
                    "entry_fee_inr": fee,
                    "avg_visit_mins": mins,
                    "is_indoor": indoor,
                    "opening_hours": tags.get("opening_hours") or "Not listed in OpenStreetMap",
                    "rating": None,
                    "source": "OpenStreetMap Overpass",
                })

    # 3. Ensure every Indian destination has at least attractions, 3 hotel tiers, and dietary restaurants
    if len(attractions) < 4 or len(hotels) < 3 or len(restaurants) < 2:
        gen_att, gen_hot, gen_res = _synthesize_generic_india_places(destination_name, lat, lon)
        if len(attractions) < 4:
            for item in gen_att:
                if item["name"].lower() not in seen_names:
                    attractions.append(item)
        if len(hotels) < 3:
            existing_tiers = {h["tier"] for h in hotels}
            for h in gen_hot:
                if h["tier"] not in existing_tiers:
                    hotels.append(h)
        if len(restaurants) < 2:
            for r in gen_res:
                if r["name"].lower() not in seen_names:
                    restaurants.append(r)

    result = (attractions, hotels, restaurants)
    _PLACES_CACHE[cache_key] = result
    return result
