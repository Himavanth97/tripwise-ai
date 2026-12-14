import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure tests run cleanly against an isolated SQLite DB
os.environ["DATABASE_URL"] = "sqlite:///./test_tripwise.db"
os.environ["LLM_API_KEY"] = ""

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402
from app.database import init_db  # noqa: E402


@pytest.fixture(scope="module")
def client():
    db_file = Path("./test_tripwise.db")
    if db_file.exists():
        db_file.unlink()
    init_db()
    with TestClient(app) as c:
        yield c
    if db_file.exists():
        db_file.unlink()


def test_health_and_cities(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert res.json()["database"] == "sqlite"

    cities_res = client.get("/api/places/cities?q=Jaipur")
    assert cities_res.status_code == 200
    assert any(c["name"] == "Jaipur" for c in cities_res.json()["cities"])

    root_res = client.get("/")
    assert root_res.status_code == 200
    assert "TripWise AI" in root_res.text

    spa_res = client.get("/share/sample123")
    assert spa_res.status_code == 200
    assert "TripWise AI" in spa_res.text


def test_auth_trip_plan_budget_and_assistant(client):
    # 1. Register user
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Aarav Sharma",
            "email": "aarav@tripwise.in",
            "password": "password123",
            "default_dietary": "Jain",
            "default_travel_style": "Couple",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "aarav@tripwise.in"

    # 2. Plan a tight-budget India trip (New Delhi -> Jaipur) to trigger over-budget alternatives
    plan_res = client.post(
        "/api/trips/plan",
        headers=headers,
        json={
            "origin_city": "New Delhi",
            "destination": "Jaipur",
            "duration_days": 3,
            "budget_inr": 6500,
            "travellers": 2,
            "travel_style": "Couple",
            "interests": ["Heritage", "Shopping", "Food"],
            "dietary_preference": "Veg",
        },
    )
    assert plan_res.status_code == 201
    trip = plan_res.json()
    assert trip["destination"] == "Jaipur"
    assert len(trip["itinerary_data"]) == 3
    assert len(trip["places_data"]) >= 6
    assert trip["places_data"][0]["match_score"] > 0
    assert trip["budget_breakdown"]["currency"] == "INR"
    assert trip["budget_breakdown"]["is_over_budget"] is True
    assert len(trip["budget_breakdown"]["cheaper_alternatives"]) >= 1

    # 3. Verify public share link works without auth
    pub = client.get(f"/api/trips/public/{trip['share_slug']}")
    assert pub.status_code == 200
    assert pub.json()["id"] == trip["id"]

    # 4. Grounded assistant questions
    q_food = client.post(
        "/api/assistant/chat",
        json={"trip_id": trip["id"], "message": "Which vegetarian restaurants are near my Day 2 stops?"},
    )
    assert q_food.status_code == 200
    food_data = q_food.json()
    assert food_data["grounded"] is True
    assert len(food_data["references"]) >= 1

    q_rain = client.post(
        "/api/assistant/chat",
        json={"trip_id": trip["id"], "message": "What indoor places can I visit if it rains?"},
    )
    assert q_rain.status_code == 200
    assert "indoor" in q_rain.json()["reply"].lower()

    # 5. Update and list my trips
    patch = client.patch(
        f"/api/trips/{trip['id']}",
        headers=headers,
        json={"title": "Pink City Weekend", "budget_inr": 25000},
    )
    assert patch.status_code == 200
    assert patch.json()["title"] == "Pink City Weekend"
    assert patch.json()["budget_breakdown"]["user_budget_inr"] == 25000

    my_trips = client.get("/api/trips", headers=headers)
    assert my_trips.status_code == 200
    assert len(my_trips.json()) == 1
