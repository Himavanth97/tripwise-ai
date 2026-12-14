# TripWise AI — All-India Intelligent Travel Planning & Recommendation System

**TripWise AI** is a full-stack intelligent travel planning platform tailored specifically for **India** (covering metros, heritage cities, hill stations, beaches, and pilgrimage destinations across Indian states and UTs, with all pricing in **INR ₹**).

---

## Key Features

1. **All-India Trip Planning Input Form**
   - Supports any Indian origin city and destination (with built-in Indian city/state autocomplete + live OpenStreetMap Nominatim geocoding).
   - Captures travel dates, duration (1–14 days), total INR ₹ budget, traveller count, travel style (`Solo`, `Couple`, `Family`, `Friends`), interests (`Heritage`, `Nature`, `Spirituality`, `Adventure`, `Beaches`, `Food`, `Shopping`), and dietary preference (`Veg`, `Non-Veg`, `Jain`).
2. **Places Discovery & ML Ranking (Scikit-learn)**
   - Queries **OpenStreetMap Overpass API** + curated India destination enrichment.
   - Uses **Scikit-learn TF-IDF + Cosine Similarity** to rank attractions, hotels, and restaurants against user interests, travel style, dietary preference, and budget tier.
3. **Hotels & Dietary-Aware Dining (INR ₹)**
   - Categorizes stays into `Budget`, `Mid-Range`, and `Luxury` tiers in INR ₹/night with distance to centre.
   - Filters restaurants by `Veg`, `Jain`, and `Non-Veg` suitability.
4. **Route Optimization & Interactive OpenStreetMap (OSRM + Leaflet)**
   - Clusters attractions geographically per day using **K-Means** and orders stops via **OSRM** road distance matrices (with Haversine road-factor fallback).
   - Generates structured **Morning / Afternoon / Evening** schedules and renders numbered day-wise markers and OSRM polylines on **React-Leaflet**.
5. **INR ₹ Budget Management & Over-Budget Alerts**
   - Estimates Intercity Transport (Train/Bus/Flight/Cab based on corridor distance), Local Transport, Stay, Food, and Entry Tickets/Activities.
   - Flags over-budget plans and proposes actionable cheaper alternatives with estimated savings in ₹.
6. **Grounded AI Travel Assistant**
   - Supports **Gemini** (`GEMINI_API_KEY` / `LLM_API_KEY`) or **OpenAI** (`OPENAI_API_KEY` / `LLM_API_KEY`), with a built-in deterministic grounded engine fallback if no API key is configured.
   - Strictly grounded in retrieved trip, place, hotel, restaurant, and budget data—no hallucinated prices or opening hours—with clickable place chips that focus map pins.
7. **Authentication & Public Trip Sharing**
   - JWT authentication (`Sign Up` / `Log In`) to save, edit, and manage trips.
   - One-click **Share Public Trip Link** (`/share/<slug>`) for read-only itinerary viewing.

---

## Project Structure

```text
tripwise-ai/
├── database/
│   └── schema.sql               # MySQL 8.0 schema (Aiven / Railway compatible)
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py              # FastAPI entry point, CORS, lifespan DB auto-migration
│   │   ├── config.py            # Settings (DATABASE_URL w/ SQLite fallback, JWT, LLM)
│   │   ├── database.py          # SQLAlchemy engine (MySQL+PyMySQL & SQLite)
│   │   ├── models.py            # User, Trip, ItineraryItem, ChatMessage
│   │   ├── schemas.py           # Pydantic v2 schemas
│   │   ├── auth.py              # PBKDF2-SHA256 hashing & JWT auth
│   │   ├── data/india_knowledge.py
│   │   ├── routers/             # auth, places, trips, assistant
│   │   └── services/            # geocoder, places, recommender, routing, budget, assistant
│   └── tests/test_api.py
├── frontend/
│   ├── vercel.json              # SPA + /share/:slug rewrites
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── api/client.js        # Uses VITE_API_BASE_URL
│       ├── context/AuthContext.jsx
│       └── components/          # Form, Dashboard, Leaflet Map, Budget, Chat, Auth, Saved Trips
├── render.yaml                  # Render Web Service deployment blueprint
└── README.md
```

---

## Local Development Setup

### 1. Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Leave `DATABASE_URL` empty in `.env` to auto-use local SQLite (`./tripwise.db`), or set a MySQL URL:
```env
DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:PORT/tripwise_ai
```

Run the backend server:
```bash
uvicorn app.main:app --reload --port 8000
```

Run automated tests:
```bash
pytest -v
```

### 2. Frontend (React + Vite + Tailwind + Leaflet)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000` during local development.

---

## Live Public Deployment Guide (3 Steps)

### Step 1: Cloud MySQL Database (Aiven or Railway)
1. Provision a free MySQL instance on **Aiven** or **Railway MySQL**.
2. Optionally run [`database/schema.sql`](./database/schema.sql) (FastAPI also auto-creates tables via SQLAlchemy on startup).
3. Copy your MySQL connection string in PyMySQL format:
   `mysql+pymysql://<USER>:<PASSWORD>@<HOST>:<PORT>/<DB_NAME>?ssl-mode=REQUIRED`

### Step 2: Deploy Backend to Render (or Railway)
1. Push this repository to GitHub.
2. Create a new **Blueprint** or **Web Service** on **Render** pointing to `backend` (uses [`render.yaml`](./render.yaml) or [`backend/Dockerfile`](./backend/Dockerfile)).
3. Set environment variables on Render:
   - `DATABASE_URL` = your Aiven/Railway MySQL URL
   - `JWT_SECRET_KEY` = strong random secret
   - `LLM_API_KEY` = your Gemini (`AIza...`) or OpenAI (`sk-...`) API key *(optional — built-in grounded fallback works without a key)*
   - `CORS_ORIGINS` = `https://your-vercel-app.vercel.app` (or `*` for open access)
4. Deploy and copy your live backend URL (e.g. `https://tripwise-ai-backend.onrender.com`).

### Step 3: Deploy Frontend to Vercel
1. Import the same GitHub repository in **Vercel**.
2. Set **Root Directory** to `frontend`.
3. Add environment variable:
   - `VITE_API_BASE_URL` = `https://tripwise-ai-backend.onrender.com`
4. Deploy (SPA routing including `/share/:slug` is configured in [`frontend/vercel.json`](./frontend/vercel.json)).
