import React, { useEffect, useMemo } from "react";
import L from "leaflet";
import { MapContainer, Marker, Polyline, Popup, TileLayer, useMap } from "react-leaflet";
import { formatINR } from "../api/client";

const DAY_COLORS = ["#2563eb", "#0d9488", "#d97706", "#7c3aed", "#db2777", "#059669"];

function createNumberedIcon(label, bgColor, highlighted = false) {
  const size = highlighted ? 36 : 30;
  const ring = highlighted ? "box-shadow: 0 0 0 4px rgba(251,191,36,0.85), 0 4px 10px rgba(0,0,0,0.35);" : "box-shadow: 0 2px 6px rgba(0,0,0,0.35);";
  return L.divIcon({
    className: "custom-pin-icon",
    html: `<div style="width:${size}px;height:${size}px;border-radius:9999px;background:${bgColor};color:#fff;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center;border:2px solid #fff;${ring}">${label}</div>`,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -size / 2],
  });
}

function MapViewportController({ points, focusedPin }) {
  const map = useMap();

  useEffect(() => {
    if (focusedPin && typeof focusedPin.lat === "number" && typeof focusedPin.lon === "number") {
      map.flyTo([focusedPin.lat, focusedPin.lon], 15, { duration: 0.7 });
      return;
    }
    if (points.length > 0) {
      const bounds = L.latLngBounds(points.map((p) => [p.lat, p.lon]));
      map.fitBounds(bounds, { padding: [38, 38], maxZoom: 14 });
    }
  }, [map, points, focusedPin]);

  return null;
}

export default function InteractiveMap({
  trip,
  activeDay = "all",
  focusedPin = null,
  showHotels = true,
  showRestaurants = true,
}) {
  const visibleDays = useMemo(() => {
    if (!trip?.itinerary_data) return [];
    if (activeDay === "all") return trip.itinerary_data;
    return trip.itinerary_data.filter((d) => d.day_number === Number(activeDay));
  }, [trip, activeDay]);

  const stopMarkers = useMemo(() => {
    const list = [];
    visibleDays.forEach((day) => {
      const color = DAY_COLORS[(day.day_number - 1) % DAY_COLORS.length];
      (day.stops || []).forEach((stop) => {
        list.push({ ...stop, day_number: day.day_number, color });
      });
    });
    return list;
  }, [visibleDays]);

  const allPoints = useMemo(() => {
    const pts = stopMarkers.map((s) => ({ lat: s.lat, lon: s.lon }));
    if (pts.length === 0 && trip) {
      pts.push({ lat: trip.destination_lat, lon: trip.destination_lon });
    }
    return pts;
  }, [stopMarkers, trip]);

  if (!trip) return null;

  return (
    <div className="relative h-full min-h-[380px] w-full overflow-hidden rounded-2xl border border-slate-200 bg-slate-100">
      <MapContainer
        center={[trip.destination_lat, trip.destination_lon]}
        zoom={12}
        className="h-full min-h-[380px] w-full"
        scrollWheelZoom={true}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <MapViewportController points={allPoints} focusedPin={focusedPin} />

        {/* Day-wise OSRM polylines */}
        {visibleDays.map((day) => {
          const color = DAY_COLORS[(day.day_number - 1) % DAY_COLORS.length];
          const positions =
            day.route_geometry && day.route_geometry.length >= 2
              ? day.route_geometry
              : (day.stops || []).map((s) => [s.lat, s.lon]);
          if (positions.length < 2) return null;
          return (
            <Polyline
              key={`route-day-${day.day_number}`}
              positions={positions}
              pathOptions={{ color, weight: 4, opacity: 0.8, dashArray: activeDay === "all" ? "6 6" : undefined }}
            />
          );
        })}

        {/* Numbered Itinerary Stop Markers */}
        {stopMarkers.map((stop) => {
          const isFocused = focusedPin?.place_id === stop.place_id;
          return (
            <Marker
              key={`stop-${stop.day_number}-${stop.place_id}`}
              position={[stop.lat, stop.lon]}
              icon={createNumberedIcon(
                activeDay === "all" ? `D${stop.day_number}.${stop.stop_order}` : `${stop.stop_order}`,
                stop.color,
                isFocused
              )}
            >
              <Popup>
                <div className="min-w-[180px] text-sm">
                  <div className="text-xs font-bold uppercase tracking-wide text-blue-700">
                    Day {stop.day_number} • {stop.slot} (#{stop.stop_order})
                  </div>
                  <div className="mt-0.5 font-bold text-slate-900">{stop.name}</div>
                  <div className="text-xs text-slate-600">{stop.category}</div>
                  <div className="mt-1 text-xs text-slate-700">
                    Entry: {stop.entry_fee_inr > 0 ? formatINR(stop.entry_fee_inr) : "Free"} •{" "}
                    {stop.is_indoor ? "Indoor" : "Outdoor"}
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}

        {/* Optional Hotel Markers */}
        {showHotels &&
          (trip.hotels_data || []).slice(0, 5).map((h) => (
            <Marker
              key={`hotel-${h.id}`}
              position={[h.lat, h.lon]}
              icon={createNumberedIcon("H", "#6d28d9", focusedPin?.place_id === h.id)}
            >
              <Popup>
                <div className="text-sm">
                  <div className="text-xs font-bold text-purple-700">{h.tier} Stay</div>
                  <div className="font-bold text-slate-900">{h.name}</div>
                  <div className="text-xs text-slate-600">
                    ~{formatINR(h.price_per_night_inr)}/night • {h.distance_to_center_km} km from centre
                  </div>
                </div>
              </Popup>
            </Marker>
          ))}

        {/* Optional Restaurant Markers */}
        {showRestaurants &&
          (trip.restaurants_data || []).slice(0, 6).map((r) => (
            <Marker
              key={`rest-${r.id}`}
              position={[r.lat, r.lon]}
              icon={createNumberedIcon("R", "#ea580c", focusedPin?.place_id === r.id)}
            >
              <Popup>
                <div className="text-sm">
                  <div className="text-xs font-bold text-orange-700">
                    {(r.dietary_tags || []).join(" / ")} Dining
                  </div>
                  <div className="font-bold text-slate-900">{r.name}</div>
                  <div className="text-xs text-slate-600">
                    {r.cuisine} • ~{formatINR(r.avg_meal_cost_inr)}/meal
                  </div>
                </div>
              </Popup>
            </Marker>
          ))}

        {/* Focused discovery pin if not in active stops */}
        {focusedPin &&
          !stopMarkers.some((s) => s.place_id === focusedPin.place_id) &&
          !(trip.hotels_data || []).some((h) => h.id === focusedPin.place_id) &&
          !(trip.restaurants_data || []).some((r) => r.id === focusedPin.place_id) && (
            <Marker
              position={[focusedPin.lat, focusedPin.lon]}
              icon={createNumberedIcon("★", "#0f172a", true)}
            >
              <Popup>
                <div className="text-sm font-bold text-slate-900">{focusedPin.name}</div>
              </Popup>
            </Marker>
          )}
      </MapContainer>

      {/* Map Legend Overlay */}
      <div className="pointer-events-none absolute bottom-3 left-3 z-[400] flex flex-wrap gap-2 rounded-xl bg-white/95 px-3 py-1.5 text-xs font-medium text-slate-700 shadow-md backdrop-blur">
        <span className="inline-flex items-center gap-1">
          <span className="h-2.5 w-2.5 rounded-full bg-blue-600" /> Stops
        </span>
        {showHotels && (
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded-full bg-purple-700" /> H: Hotels
          </span>
        )}
        {showRestaurants && (
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded-full bg-orange-600" /> R: Food
          </span>
        )}
      </div>
    </div>
  );
}
