from typing import Any, Dict, List, Tuple
import httpx
import numpy as np
from sklearn.cluster import KMeans

from app.config import get_settings
from app.services.geocoder import haversine_km

settings = get_settings()

SLOTS = ["Morning", "Afternoon", "Evening"]


async def _osrm_distance_matrix(coords: List[Tuple[float, float]]) -> Tuple[List[List[float]], List[List[float]]]:
    """Query OSRM Table API for real road distances (km) & durations (mins). Falls back to Haversine."""
    n = len(coords)
    if n <= 1:
        return [[0.0] * n for _ in range(n)], [[0.0] * n for _ in range(n)]

    coord_str = ";".join(f"{lon:.5f},{lat:.5f}" for lat, lon in coords)
    try:
        async with httpx.AsyncClient(timeout=settings.EXTERNAL_HTTP_TIMEOUT) as client:
            resp = await client.get(
                f"{settings.OSRM_URL}/table/v1/driving/{coord_str}",
                params={"annotations": "distance,duration"},
            )
            if resp.status_code == 200:
                data = resp.json()
                distances = data.get("distances")
                durations = data.get("durations")
                if distances and durations:
                    km_mat = [[round((d or 0.0) / 1000.0, 2) for d in row] for row in distances]
                    min_mat = [[round((t or 0.0) / 60.0, 1) for t in row] for row in durations]
                    return km_mat, min_mat
    except Exception:
        pass

    # Fallback: Haversine * 1.32 Indian road winding factor, 26 km/h average urban speed
    km_mat = [[0.0] * n for _ in range(n)]
    min_mat = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                road_km = round(haversine_km(coords[i][0], coords[i][1], coords[j][0], coords[j][1]) * 1.32, 2)
                km_mat[i][j] = road_km
                min_mat[i][j] = round((road_km / 26.0) * 60.0, 1)
    return km_mat, min_mat


async def _osrm_route_geometry(coords: List[Tuple[float, float]]) -> List[List[float]]:
    """Fetch OSRM road polyline as [[lat, lon], ...]. Falls back to direct stop sequence."""
    if len(coords) < 2:
        return [[lat, lon] for lat, lon in coords]

    coord_str = ";".join(f"{lon:.5f},{lat:.5f}" for lat, lon in coords)
    try:
        async with httpx.AsyncClient(timeout=settings.EXTERNAL_HTTP_TIMEOUT) as client:
            resp = await client.get(
                f"{settings.OSRM_URL}/route/v1/driving/{coord_str}",
                params={"overview": "full", "geometries": "geojson"},
            )
            if resp.status_code == 200:
                data = resp.json()
                routes = data.get("routes") or []
                if routes:
                    geojson_coords = routes[0].get("geometry", {}).get("coordinates", [])
                    if geojson_coords:
                        return [[round(c[1], 5), round(c[0], 5)] for c in geojson_coords]
    except Exception:
        pass

    return [[round(lat, 5), round(lon, 5)] for lat, lon in coords]


def _cluster_into_days(places: List[Dict[str, Any]], duration_days: int) -> List[List[Dict[str, Any]]]:
    """Group top attractions into compact geographic day clusters using KMeans + capacity balancing."""
    if not places:
        return [[] for _ in range(duration_days)]

    target_total = min(len(places), duration_days * 3)
    selected = places[:target_total]

    if duration_days == 1 or len(selected) <= 2:
        buckets: List[List[Dict[str, Any]]] = [[] for _ in range(duration_days)]
        for i, p in enumerate(selected):
            buckets[i % duration_days].append(p)
        return buckets

    k = min(duration_days, len(selected))
    coords = np.array([[p["lat"], p["lon"]] for p in selected])
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels = kmeans.fit_predict(coords)

    raw_clusters: Dict[int, List[Dict[str, Any]]] = {i: [] for i in range(k)}
    for place, label in zip(selected, labels):
        raw_clusters[int(label)].append(place)

    # Balance clusters so no single day gets >3 stops while another is empty
    buckets = [[] for _ in range(duration_days)]
    ordered_groups = sorted(raw_clusters.values(), key=lambda g: len(g), reverse=True)
    overflow: List[Dict[str, Any]] = []

    for idx, group in enumerate(ordered_groups):
        if idx < duration_days:
            buckets[idx] = group[:3]
            overflow.extend(group[3:])
        else:
            overflow.extend(group)

    for item in overflow:
        # Place overflow into the non-full day whose centroid is closest
        non_full = [d for d in range(duration_days) if len(buckets[d]) < 3]
        if not non_full:
            break
        best_day = non_full[0]
        best_dist = float("inf")
        for d in non_full:
            if not buckets[d]:
                best_day = d
                break
            clat = sum(x["lat"] for x in buckets[d]) / len(buckets[d])
            clon = sum(x["lon"] for x in buckets[d]) / len(buckets[d])
            dist = haversine_km(clat, clon, item["lat"], item["lon"])
            if dist < best_dist:
                best_dist = dist
                best_day = d
        buckets[best_day].append(item)

    return buckets


def _nearest_neighbor_order(day_places: List[Dict[str, Any]], km_mat: List[List[float]]) -> List[int]:
    """Order stops greedily by nearest road distance starting from the highest-scoring attraction."""
    n = len(day_places)
    if n <= 1:
        return list(range(n))

    visited = [0]
    remaining = set(range(1, n))
    while remaining:
        curr = visited[-1]
        nxt = min(remaining, key=lambda j: km_mat[curr][j])
        visited.append(nxt)
        remaining.remove(nxt)
    return visited


async def build_optimized_itinerary(
    ranked_attractions: List[Dict[str, Any]],
    duration_days: int,
    destination_name: str,
) -> List[Dict[str, Any]]:
    """Build a day-wise Morning/Afternoon/Evening itinerary with OSRM road distances & polylines."""
    day_buckets = _cluster_into_days(ranked_attractions, duration_days)
    days_out: List[Dict[str, Any]] = []

    for day_idx, bucket in enumerate(day_buckets, start=1):
        if not bucket:
            days_out.append({
                "day_number": day_idx,
                "theme": f"Leisure & Local Exploration in {destination_name}",
                "total_distance_km": 0.0,
                "total_travel_mins": 0.0,
                "estimated_day_entry_inr": 0,
                "stops": [],
                "route_geometry": [],
            })
            continue

        coords = [(p["lat"], p["lon"]) for p in bucket]
        km_mat, min_mat = await _osrm_distance_matrix(coords)
        order = _nearest_neighbor_order(bucket, km_mat)

        ordered_places = [bucket[i] for i in order]
        ordered_coords = [(p["lat"], p["lon"]) for p in ordered_places]
        route_geometry = await _osrm_route_geometry(ordered_coords)

        stops: List[Dict[str, Any]] = []
        total_km = 0.0
        total_mins = 0.0
        total_entry = 0

        for pos, orig_idx in enumerate(order):
            place = bucket[orig_idx]
            leg_km = 0.0
            leg_mins = 0.0
            if pos > 0:
                prev_orig = order[pos - 1]
                leg_km = km_mat[prev_orig][orig_idx]
                leg_mins = min_mat[prev_orig][orig_idx]
                total_km += leg_km
                total_mins += leg_mins

            slot = SLOTS[min(pos, len(SLOTS) - 1)]
            entry_inr = int(place.get("entry_fee_inr", 0))
            total_entry += entry_inr

            stops.append({
                "stop_order": pos + 1,
                "slot": slot,
                "place_id": place["id"],
                "name": place["name"],
                "category": place["category"],
                "lat": place["lat"],
                "lon": place["lon"],
                "entry_fee_inr": entry_inr,
                "avg_visit_mins": int(place.get("avg_visit_mins", 90)),
                "is_indoor": bool(place.get("is_indoor", False)),
                "opening_hours": place.get("opening_hours", "Not listed in OpenStreetMap"),
                "travel_from_prev_km": round(leg_km, 2),
                "travel_from_prev_mins": round(leg_mins, 1),
                "match_score": float(place.get("match_score", 0.0)),
                "notes": place.get("description", ""),
            })

        # Derive a crisp day theme from top interest categories
        day_interests: List[str] = []
        for orig_idx in order:
            for tag in bucket[orig_idx].get("interests", []):
                if tag not in day_interests:
                    day_interests.append(tag)
        theme_label = " & ".join(day_interests[:2]) if day_interests else "City Highlights"

        days_out.append({
            "day_number": day_idx,
            "theme": f"Day {day_idx}: {theme_label} Trail",
            "total_distance_km": round(total_km, 2),
            "total_travel_mins": round(total_mins, 1),
            "estimated_day_entry_inr": total_entry,
            "stops": stops,
            "route_geometry": route_geometry,
        })

    return days_out
