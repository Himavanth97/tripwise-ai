from typing import Any, Dict, List
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


STYLE_KEYWORDS = {
    "Solo": "flexible budget hostel walk culture cafe viewpoint adventure",
    "Family": "museum garden temple heritage safe comfortable palace park lake",
    "Friends": "adventure beach market nightlife trek waterfall fort street food",
    "Couple": "sunset lakefront palace garden heritage cafe quiet scenic beach",
}

DIETARY_KEYWORDS = {
    "Veg": "veg pure vegetarian sattvic thali mithai",
    "Jain": "jain pure veg sattvic vegetarian no-onion",
    "Non-Veg": "non-veg seafood mughlai biryani tandoor regional",
}


def _build_user_profile_text(
    interests: List[str],
    travel_style: str,
    dietary_preference: str,
    budget_per_person_day_inr: float,
) -> str:
    tier_hint = (
        "free budget low cost street"
        if budget_per_person_day_inr < 2200
        else "mid-range boutique heritage"
        if budget_per_person_day_inr < 5500
        else "luxury premium palace resort fine dining"
    )
    return " ".join(
        [
            " ".join(interests) * 2,
            STYLE_KEYWORDS.get(travel_style, ""),
            DIETARY_KEYWORDS.get(dietary_preference, ""),
            tier_hint,
        ]
    )


def rank_attractions_tfidf(
    attractions: List[Dict[str, Any]],
    interests: List[str],
    travel_style: str,
    budget_per_person_day_inr: float,
) -> List[Dict[str, Any]]:
    """Rank attractions using Scikit-learn TF-IDF + Cosine Similarity blended with interest & fee fit."""
    if not attractions:
        return []

    user_doc = _build_user_profile_text(interests, travel_style, "Veg", budget_per_person_day_inr)
    item_docs = []
    for a in attractions:
        fee_tag = "free budget" if a.get("entry_fee_inr", 0) <= 50 else "paid monument"
        indoor_tag = "indoor" if a.get("is_indoor") else "outdoor"
        doc = " ".join([
            a.get("name", ""),
            a.get("category", ""),
            " ".join(a.get("interests", [])) * 2,
            a.get("description", ""),
            fee_tag,
            indoor_tag,
        ])
        item_docs.append(doc)

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([user_doc] + item_docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:])[0]

    interest_set = {i.lower() for i in interests}
    ranked: List[Dict[str, Any]] = []

    for idx, item in enumerate(attractions):
        item_copy = dict(item)
        tfidf_score = float(sims[idx])

        item_interests = {i.lower() for i in item_copy.get("interests", [])}
        overlap = interest_set.intersection(item_interests)
        overlap_bonus = (len(overlap) / max(1, len(interest_set))) * 0.45

        rating = item_copy.get("rating") or 4.3
        rating_norm = min(1.0, max(0.0, (rating - 3.5) / 1.5)) * 0.15

        blended = min(0.99, max(0.18, tfidf_score * 0.65 + overlap_bonus + rating_norm + 0.18))
        item_copy["match_score"] = round(blended * 100, 1)

        reasons = []
        if overlap:
            reasons.append("Matches: " + ", ".join(sorted(i.title() for i in overlap)))
        if item_copy.get("is_indoor"):
            reasons.append("Indoor / rain-safe")
        if item_copy.get("entry_fee_inr", 0) == 0:
            reasons.append("Free entry")
        if not reasons:
            reasons.append(f"Recommended for {travel_style} travel")

        item_copy["match_reasons"] = reasons
        ranked.append(item_copy)

    ranked.sort(key=lambda x: x["match_score"], reverse=True)
    return ranked


def rank_hotels_tfidf(
    hotels: List[Dict[str, Any]],
    preferred_tier: str,
    travel_style: str,
) -> List[Dict[str, Any]]:
    if not hotels:
        return []

    query_doc = f"{preferred_tier} {STYLE_KEYWORDS.get(travel_style, '')} clean central wi-fi"
    docs = [
        f"{h.get('name', '')} {h.get('tier', '')} {' '.join(h.get('amenities', []))}"
        for h in hotels
    ]

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([query_doc] + docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:])[0]

    ranked = []
    for idx, h in enumerate(hotels):
        copy = dict(h)
        tier_bonus = 0.35 if copy.get("tier") == preferred_tier else 0.05
        dist_penalty = min(0.2, copy.get("distance_to_center_km", 2.0) * 0.015)
        score = min(0.99, max(0.25, float(sims[idx]) * 0.5 + tier_bonus + 0.35 - dist_penalty))
        copy["match_score"] = round(score * 100, 1)
        ranked.append(copy)

    ranked.sort(key=lambda x: x["match_score"], reverse=True)
    return ranked


def rank_restaurants_tfidf(
    restaurants: List[Dict[str, Any]],
    dietary_preference: str,
    budget_per_person_day_inr: float,
) -> List[Dict[str, Any]]:
    if not restaurants:
        return []

    query_doc = f"{DIETARY_KEYWORDS.get(dietary_preference, '')} indian regional dining"
    docs = [
        f"{r.get('name', '')} {r.get('cuisine', '')} {' '.join(r.get('dietary_tags', []))}"
        for r in restaurants
    ]

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([query_doc] + docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:])[0]

    ranked = []
    for idx, r in enumerate(restaurants):
        copy = dict(r)
        tags = copy.get("dietary_tags", [])
        diet_match = dietary_preference in tags or (dietary_preference == "Veg" and "Jain" in tags)
        diet_bonus = 0.40 if diet_match else -0.25
        cost_bonus = 0.12 if (budget_per_person_day_inr < 2500 and copy.get("avg_meal_cost_inr", 400) <= 350) else 0.06
        score = min(0.99, max(0.15, float(sims[idx]) * 0.45 + diet_bonus + cost_bonus + 0.25))
        copy["match_score"] = round(score * 100, 1)
        ranked.append(copy)

    # Sort strict dietary matches first, then by TF-IDF match score
    ranked.sort(
        key=lambda x: (
            dietary_preference in x.get("dietary_tags", []),
            x["match_score"],
        ),
        reverse=True,
    )
    return ranked
