import React, { useState } from "react";
import { BedDouble, MapPin, Star, Utensils } from "lucide-react";
import { formatINR } from "../api/client";

const TIER_STYLES = {
  Budget: "bg-emerald-100 text-emerald-800",
  "Mid-Range": "bg-blue-100 text-blue-800",
  Luxury: "bg-purple-100 text-purple-800",
};

export default function HotelsFoodPanel({ trip, onFocusPin }) {
  const [tierFilter, setTierFilter] = useState("All");
  const [dietFilter, setDietFilter] = useState(trip.dietary_preference || "All");

  const hotels = (trip.hotels_data || []).filter(
    (h) => tierFilter === "All" || h.tier === tierFilter
  );

  const restaurants = (trip.restaurants_data || []).filter((r) => {
    if (dietFilter === "All") return true;
    const tags = r.dietary_tags || [];
    if (dietFilter === "Veg") return tags.includes("Veg") || tags.includes("Jain");
    return tags.includes(dietFilter);
  });

  return (
    <div className="space-y-6">
      {/* Hotels Section */}
      <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div className="flex items-center gap-2">
            <BedDouble className="h-5 w-5 text-purple-600" />
            <div>
              <h3 className="text-base font-bold text-slate-900">Recommended Stays (INR ₹/night)</h3>
              <p className="text-xs text-slate-500">
                Suggested tier for your budget: <strong>{trip.budget_breakdown?.recommended_hotel_tier}</strong>
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {["All", "Budget", "Mid-Range", "Luxury"].map((tier) => (
              <button
                key={tier}
                type="button"
                onClick={() => setTierFilter(tier)}
                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  tierFilter === tier
                    ? "bg-purple-600 text-white"
                    : "border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
                }`}
              >
                {tier}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          {hotels.map((h) => (
            <div
              key={h.id}
              className="flex flex-col justify-between rounded-xl border border-slate-200 bg-slate-50/70 p-3.5"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className={`rounded-md px-2 py-0.5 text-xs font-semibold ${TIER_STYLES[h.tier] || "bg-slate-200"}`}>
                    {h.tier}
                  </span>
                  <span className="text-sm font-bold text-slate-900">
                    {formatINR(h.price_per_night_inr)}<span className="text-xs font-normal text-slate-500">/night</span>
                  </span>
                </div>
                <h4 className="mt-2 text-sm font-bold text-slate-900">{h.name}</h4>
                <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-600">
                  <span>{h.distance_to_center_km} km from centre</span>
                  {h.rating && (
                    <span className="inline-flex items-center gap-0.5 font-semibold text-amber-700">
                      <Star className="h-3 w-3 fill-amber-400 text-amber-500" /> {h.rating}
                    </span>
                  )}
                </div>
                <div className="mt-2 flex flex-wrap gap-1">
                  {(h.amenities || []).map((am) => (
                    <span key={am} className="rounded bg-white px-2 py-0.5 text-[11px] text-slate-600 ring-1 ring-slate-200">
                      {am}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-3 flex items-center justify-between border-t border-slate-200/70 pt-2">
                <span className="text-[11px] text-slate-500">{h.source}</span>
                <button
                  type="button"
                  onClick={() => onFocusPin({ place_id: h.id, name: h.name, lat: h.lat, lon: h.lon })}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-purple-700 hover:underline"
                >
                  <MapPin className="h-3.5 w-3.5" /> Show on Map
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Restaurants Section */}
      <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div className="flex items-center gap-2">
            <Utensils className="h-5 w-5 text-orange-600" />
            <div>
              <h3 className="text-base font-bold text-slate-900">Dining &amp; Local Food</h3>
              <p className="text-xs text-slate-500">
                Filtered by dietary preference ({trip.dietary_preference})
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {["All", "Veg", "Jain", "Non-Veg"].map((diet) => (
              <button
                key={diet}
                type="button"
                onClick={() => setDietFilter(diet)}
                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                  dietFilter === diet
                    ? "bg-orange-600 text-white"
                    : "border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100"
                }`}
              >
                {diet}
              </button>
            ))}
          </div>
        </div>

        {restaurants.length === 0 ? (
          <p className="mt-4 text-sm text-slate-500">
            No restaurants explicitly tagged for "{dietFilter}" in this query. Switch to "All" to view nearby options.
          </p>
        ) : (
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {restaurants.map((r) => (
              <div
                key={r.id}
                className="flex flex-col justify-between rounded-xl border border-slate-200 bg-slate-50/70 p-3.5"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex flex-wrap gap-1">
                      {(r.dietary_tags || []).map((tag) => (
                        <span
                          key={tag}
                          className={`rounded-md px-2 py-0.5 text-[11px] font-semibold ${
                            tag === "Non-Veg"
                              ? "bg-rose-100 text-rose-800"
                              : "bg-emerald-100 text-emerald-800"
                          }`}
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                    <span className="text-xs font-bold text-slate-900">
                      ~{formatINR(r.avg_meal_cost_inr)}/meal
                    </span>
                  </div>
                  <h4 className="mt-2 text-sm font-bold text-slate-900">{r.name}</h4>
                  <p className="text-xs text-slate-600">{r.cuisine}</p>
                  <p className="mt-1 text-xs text-slate-500">
                    {r.distance_to_center_km} km from centre • Hours: {r.opening_hours}
                  </p>
                </div>

                <div className="mt-3 flex items-center justify-between border-t border-slate-200/70 pt-2">
                  <span className="text-[11px] text-slate-500">
                    {r.rating ? `★ ${r.rating}` : r.source}
                  </span>
                  <button
                    type="button"
                    onClick={() => onFocusPin({ place_id: r.id, name: r.name, lat: r.lat, lon: r.lon })}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-orange-700 hover:underline"
                  >
                    <MapPin className="h-3.5 w-3.5" /> Show on Map
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
