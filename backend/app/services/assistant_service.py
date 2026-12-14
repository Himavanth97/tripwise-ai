import json
import re
from typing import Any, Dict, List, Tuple
import httpx

from app.config import get_settings
from app.services.geocoder import haversine_km

settings = get_settings()


def _extract_day_number(question: str) -> int | None:
    match = re.search(r"day\s*(\d+)", question.lower())
    return int(match.group(1)) if match else None


def _build_grounding_context(trip_data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract compact, verified trip context for strict LLM grounding."""
    itinerary_summary = []
    for day in trip_data.get("itinerary_data", []):
        itinerary_summary.append({
            "day_number": day.get("day_number"),
            "theme": day.get("theme"),
            "total_distance_km": day.get("total_distance_km"),
            "stops": [
                {
                    "place_id": s.get("place_id"),
                    "slot": s.get("slot"),
                    "name": s.get("name"),
                    "category": s.get("category"),
                    "lat": s.get("lat"),
                    "lon": s.get("lon"),
                    "entry_fee_inr": s.get("entry_fee_inr"),
                    "is_indoor": s.get("is_indoor"),
                    "opening_hours": s.get("opening_hours"),
                }
                for s in day.get("stops", [])
            ],
        })

    return {
        "trip": {
            "origin_city": trip_data.get("origin_city"),
            "destination": trip_data.get("destination"),
            "duration_days": trip_data.get("duration_days"),
            "travellers": trip_data.get("travellers"),
            "travel_style": trip_data.get("travel_style"),
            "dietary_preference": trip_data.get("dietary_preference"),
            "interests": trip_data.get("interests"),
        },
        "budget_inr": trip_data.get("budget_breakdown"),
        "itinerary": itinerary_summary,
        "hotels": [
            {
                "id": h.get("id"),
                "name": h.get("name"),
                "tier": h.get("tier"),
                "price_per_night_inr": h.get("price_per_night_inr"),
                "distance_to_center_km": h.get("distance_to_center_km"),
                "rating": h.get("rating"),
                "lat": h.get("lat"),
                "lon": h.get("lon"),
                "price_note": h.get("price_note"),
            }
            for h in trip_data.get("hotels_data", [])[:8]
        ],
        "restaurants": [
            {
                "id": r.get("id"),
                "name": r.get("name"),
                "cuisine": r.get("cuisine"),
                "dietary_tags": r.get("dietary_tags"),
                "avg_meal_cost_inr": r.get("avg_meal_cost_inr"),
                "distance_to_center_km": r.get("distance_to_center_km"),
                "rating": r.get("rating"),
                "opening_hours": r.get("opening_hours"),
                "lat": r.get("lat"),
                "lon": r.get("lon"),
            }
            for r in trip_data.get("restaurants_data", [])[:10]
        ],
        "all_attractions": [
            {
                "id": p.get("id"),
                "name": p.get("name"),
                "category": p.get("category"),
                "is_indoor": p.get("is_indoor"),
                "entry_fee_inr": p.get("entry_fee_inr"),
                "opening_hours": p.get("opening_hours"),
                "rating": p.get("rating"),
                "lat": p.get("lat"),
                "lon": p.get("lon"),
            }
            for p in trip_data.get("places_data", [])[:16]
        ],
    }


def _find_references_in_text(reply_text: str, trip_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Match mentioned place/hotel/restaurant names back to map pin coordinates."""
    refs: List[Dict[str, Any]] = []
    seen = set()
    lower_reply = reply_text.lower()

    day_by_place: Dict[str, int] = {}
    for day in trip_data.get("itinerary_data", []):
        for stop in day.get("stops", []):
            day_by_place[stop["place_id"]] = day["day_number"]

    for p in trip_data.get("places_data", []):
        if p["name"].lower() in lower_reply and p["id"] not in seen:
            seen.add(p["id"])
            refs.append({
                "place_id": p["id"],
                "name": p["name"],
                "kind": "attraction",
                "lat": p["lat"],
                "lon": p["lon"],
                "day_number": day_by_place.get(p["id"]),
            })

    for h in trip_data.get("hotels_data", []):
        if h["name"].lower() in lower_reply and h["id"] not in seen:
            seen.add(h["id"])
            refs.append({
                "place_id": h["id"],
                "name": h["name"],
                "kind": "hotel",
                "lat": h["lat"],
                "lon": h["lon"],
                "day_number": None,
            })

    for r in trip_data.get("restaurants_data", []):
        if r["name"].lower() in lower_reply and r["id"] not in seen:
            seen.add(r["id"])
            refs.append({
                "place_id": r["id"],
                "name": r["name"],
                "kind": "restaurant",
                "lat": r["lat"],
                "lon": r["lon"],
                "day_number": None,
            })

    return refs[:6]


def _deterministic_grounded_reply(question: str, trip_data: Dict[str, Any]) -> str:
    """Strict data-grounded fallback assistant when LLM_API_KEY is not configured."""
    q = question.lower()
    dest = trip_data.get("destination", "your destination")
    budget = trip_data.get("budget_breakdown", {})
    itinerary = trip_data.get("itinerary_data", [])
    hotels = trip_data.get("hotels_data", [])
    restaurants = trip_data.get("restaurants_data", [])
    places = trip_data.get("places_data", [])

    # 1. Rain / Indoor query
    if any(w in q for w in ["rain", "indoor", "monsoon", "umbrella", "weather"]):
        indoor_places = [p for p in places if p.get("is_indoor")]
        if not indoor_places:
            return f"None of the retrieved OpenStreetMap listings for {dest} are explicitly tagged as indoor. Please check local museum or temple hours before heading out."
        lines = [f"Here are indoor / rain-safe options retrieved for **{dest}**:"]
        for p in indoor_places[:5]:
            fee = f"₹{p['entry_fee_inr']}" if p.get("entry_fee_inr", 0) > 0 else "Free entry"
            lines.append(f"- **{p['name']}** ({p['category']}) — {fee}; Hours: {p.get('opening_hours', 'Not listed')}")
        return "\n".join(lines)

    # 2. Food / Vegetarian / Jain / Restaurant near Day N
    if any(w in q for w in ["veg", "jain", "food", "eat", "restaurant", "dining", "lunch", "dinner", "cafe"]):
        want_jain = "jain" in q
        want_veg = "veg" in q or trip_data.get("dietary_preference") in {"Veg", "Jain"}
        filtered = restaurants
        if want_jain:
            filtered = [r for r in restaurants if "Jain" in r.get("dietary_tags", [])] or restaurants
        elif want_veg:
            filtered = [r for r in restaurants if "Veg" in r.get("dietary_tags", []) or "Jain" in r.get("dietary_tags", [])] or restaurants

        day_num = _extract_day_number(q)
        target_stops = []
        if day_num:
            for d in itinerary:
                if d.get("day_number") == day_num:
                    target_stops = d.get("stops", [])
        if target_stops and filtered:
            # Sort restaurants by closest distance to Day N's stops
            def min_dist_to_day(r):
                return min(haversine_km(r["lat"], r["lon"], s["lat"], s["lon"]) for s in target_stops)

            ranked = sorted(filtered, key=min_dist_to_day)
            lines = [f"Closest {'Jain / ' if want_jain else ''}{'Vegetarian ' if want_veg else ''}restaurants to your **Day {day_num}** stops in {dest}:"]
            for r in ranked[:4]:
                d_km = min_dist_to_day(r)
                lines.append(
                    f"- **{r['name']}** ({r['cuisine']}) — ~{d_km} km from Day {day_num} route, avg meal ~₹{r['avg_meal_cost_inr']}, tags: {', '.join(r.get('dietary_tags', []))}"
                )
            return "\n".join(lines)

        lines = [f"Top matching dining options retrieved in **{dest}**:"]
        for r in filtered[:4]:
            lines.append(
                f"- **{r['name']}** ({r['cuisine']}) — avg meal ~₹{r['avg_meal_cost_inr']}, dietary: {', '.join(r.get('dietary_tags', []))}, {r['distance_to_center_km']} km from centre"
            )
        return "\n".join(lines)

    # 3. Hotel / Stay near attraction or Day N
    if any(w in q for w in ["hotel", "stay", "hostel", "resort", "accommodation", "room"]):
        day_num = _extract_day_number(q)
        anchor_stops = []
        if day_num:
            for d in itinerary:
                if d.get("day_number") == day_num:
                    anchor_stops = d.get("stops", [])

        lines = [f"Retrieved stays in **{dest}** (tariffs are estimated India tier rates):"]
        for h in hotels[:4]:
            extra = ""
            if anchor_stops:
                d_km = min(haversine_km(h["lat"], h["lon"], s["lat"], s["lon"]) for s in anchor_stops)
                extra = f" (~{d_km} km from Day {day_num} stops)"
            lines.append(f"- **{h['name']}** [{h['tier']}] — ~₹{h['price_per_night_inr']:,}/night{extra}")
        return "\n".join(lines)

    # 4. Budget / Cost / Under ₹X
    if any(w in q for w in ["budget", "cost", "price", "cheap", "save", "expensive", "₹", "rs", "inr", "fit"]):
        est = budget.get("estimated_total_inr", 0)
        usr = budget.get("user_budget_inr", 0)
        status_line = (
            f"Your current estimate is **₹{est:,}**, which is **₹{est - usr:,} over** your ₹{usr:,} target."
            if budget.get("is_over_budget")
            else f"Your current estimate is **₹{est:,}**, fitting **within** your ₹{usr:,} budget (₹{usr - est:,} buffer)."
        )
        lines = [
            status_line,
            f"- Intercity ({budget.get('intercity_mode_note')}): ₹{budget.get('intercity_transport_inr', 0):,}",
            f"- Stay ({budget.get('recommended_hotel_tier')} tier): ₹{budget.get('stay_inr', 0):,}",
            f"- Food: ₹{budget.get('food_inr', 0):,} | Local Transport: ₹{budget.get('local_transport_inr', 0):,} | Entry Fees: ₹{budget.get('activities_inr', 0):,}",
        ]
        alts = budget.get("cheaper_alternatives", [])
        if alts:
            lines.append("\n**Ways to reduce cost:**")
            for a in alts:
                lines.append(f"- {a['suggestion']} (saves ~₹{a['potential_savings_inr']:,})")
        return "\n".join(lines)

    # 5. Day-specific or general summary
    day_num = _extract_day_number(q)
    if day_num:
        for d in itinerary:
            if d.get("day_number") == day_num:
                lines = [f"**{d['theme']}** ({d['total_distance_km']} km total travel):"]
                for s in d.get("stops", []):
                    lines.append(f"- **{s['slot']}**: {s['name']} ({s['category']}, entry ₹{s['entry_fee_inr']})")
                return "\n".join(lines)

    stop_names = [s["name"] for d in itinerary for s in d.get("stops", [])][:5]
    return (
        f"Here is a grounded snapshot for your **{trip_data.get('duration_days')}-day {dest} trip** "
        f"(budget ₹{budget.get('user_budget_inr', 0):,}, estimated ₹{budget.get('estimated_total_inr', 0):,}):\n"
        f"- Key stops: {', '.join(stop_names) if stop_names else 'Leisure exploration'}\n"
        f"- Recommended hotel tier: {budget.get('recommended_hotel_tier')} | Dietary filter: {trip_data.get('dietary_preference')}\n"
        f"Ask me about vegetarian/Jain restaurants near a specific Day, indoor rainy-day places, nearby hotels, or how to trim your INR budget!"
    )


async def generate_grounded_chat_reply(question: str, trip_data: Dict[str, Any]) -> Tuple[str, str, List[Dict[str, Any]]]:
    """Call Gemini or OpenAI with strict trip grounding, or use deterministic grounded engine."""
    context = _build_grounding_context(trip_data)
    provider = settings.resolved_llm_provider
    api_key = settings.resolved_llm_key

    system_prompt = (
        "You are TripWise AI, an India travel planning assistant. "
        "STRICT GROUNDING RULE: Answer ONLY using the JSON trip context provided below. "
        "NEVER invent or guess prices, ratings, or opening hours that are not present in the context. "
        "If a rating or opening hour is missing or says 'Not listed', explicitly tell the user it is not listed in the current data source. "
        "Always quote costs in INR (₹) and refer to exact place/hotel/restaurant names from the context so the UI can highlight them on the map. "
        "Keep answers concise, practical, and formatted with clear bullet points.\n\n"
        f"TRIP CONTEXT JSON:\n{json.dumps(context, ensure_ascii=False)}"
    )

    if provider == "gemini" and api_key:
        model = settings.LLM_MODEL or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": question}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 650},
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates") or []
                    if candidates:
                        text = candidates[0]["content"]["parts"][0]["text"].strip()
                        refs = _find_references_in_text(text, trip_data)
                        return text, f"gemini:{model}", refs
        except Exception:
            pass

    if provider == "openai" and api_key:
        model = settings.LLM_MODEL or "gpt-4o-mini"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": model,
                        "temperature": 0.2,
                        "max_tokens": 650,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": question},
                        ],
                    },
                )
                if resp.status_code == 200:
                    text = resp.json()["choices"][0]["message"]["content"].strip()
                    refs = _find_references_in_text(text, trip_data)
                    return text, f"openai:{model}", refs
        except Exception:
            pass

    # Built-in grounded fallback (no hallucination, 100% derived from context)
    reply = _deterministic_grounded_reply(question, trip_data)
    refs = _find_references_in_text(reply, trip_data)
    return reply, "tripwise-grounded-engine", refs
