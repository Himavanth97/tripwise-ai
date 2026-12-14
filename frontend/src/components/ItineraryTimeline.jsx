import React from "react";
import { Clock, CloudRain, MapPin, Navigation, Sun, Ticket } from "lucide-react";
import { formatINR } from "../api/client";

const SLOT_BADGE = {
  Morning: "bg-amber-100 text-amber-800",
  Afternoon: "bg-sky-100 text-sky-800",
  Evening: "bg-indigo-100 text-indigo-800",
};

export default function ItineraryTimeline({
  itinerary,
  activeDay,
  onSelectDay,
  onFocusPin,
}) {
  const days = activeDay === "all"
    ? itinerary
    : itinerary.filter((d) => d.day_number === Number(activeDay));

  return (
    <div className="space-y-4">
      {/* Day Filter Bar */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => onSelectDay("all")}
          className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
            activeDay === "all"
              ? "bg-slate-900 text-white"
              : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
          }`}
        >
          All Days ({itinerary.length})
        </button>
        {itinerary.map((day) => (
          <button
            key={day.day_number}
            type="button"
            onClick={() => onSelectDay(day.day_number)}
            className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
              Number(activeDay) === day.day_number
                ? "bg-blue-600 text-white"
                : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            Day {day.day_number}
          </button>
        ))}
      </div>

      {/* Day Cards */}
      <div className="space-y-5">
        {days.map((day) => (
          <article
            key={day.day_number}
            className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs sm:p-5"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div>
                <h3 className="text-base font-bold text-slate-900">{day.theme}</h3>
                <p className="text-xs text-slate-500">
                  {day.stops.length} stops • Road travel: {day.total_distance_km} km (~{Math.round(day.total_travel_mins)} mins)
                </p>
              </div>
              <span className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700">
                Tickets: {day.estimated_day_entry_inr > 0 ? formatINR(day.estimated_day_entry_inr) : "Free"}/person
              </span>
            </div>

            {day.stops.length === 0 ? (
              <p className="mt-3 text-sm text-slate-500">
                Open day for local markets, relaxed cafes, or optional excursions.
              </p>
            ) : (
              <ol className="mt-4 space-y-3">
                {day.stops.map((stop) => (
                  <li
                    key={`${day.day_number}-${stop.place_id}`}
                    className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 transition hover:border-blue-300 hover:bg-blue-50/30"
                  >
                    {stop.travel_from_prev_km > 0 && (
                      <div className="mb-2 flex items-center gap-1.5 text-xs font-medium text-teal-700">
                        <Navigation className="h-3.5 w-3.5" />
                        <span>
                          {stop.travel_from_prev_km} km (~{Math.round(stop.travel_from_prev_mins)} mins drive from previous stop)
                        </span>
                      </div>
                    )}

                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="inline-flex h-6 w-6 items-center justify-center rounded-full bg-blue-600 text-xs font-bold text-white">
                            {stop.stop_order}
                          </span>
                          <span className={`rounded-md px-2 py-0.5 text-xs font-semibold ${SLOT_BADGE[stop.slot] || "bg-slate-200 text-slate-700"}`}>
                            {stop.slot}
                          </span>
                          <span className="text-xs font-medium text-slate-500">{stop.category}</span>
                          {stop.match_score > 0 && (
                            <span className="rounded-md bg-emerald-100 px-2 py-0.5 text-xs font-semibold text-emerald-800">
                              {Math.round(stop.match_score)}% Match
                            </span>
                          )}
                        </div>

                        <h4 className="mt-1.5 text-sm font-bold text-slate-900 sm:text-base">
                          {stop.name}
                        </h4>
                        {stop.notes && (
                          <p className="mt-1 text-xs leading-relaxed text-slate-600">{stop.notes}</p>
                        )}

                        <div className="mt-2.5 flex flex-wrap items-center gap-3 text-xs text-slate-600">
                          <span className="inline-flex items-center gap-1">
                            <Ticket className="h-3.5 w-3.5 text-slate-400" />
                            {stop.entry_fee_inr > 0 ? formatINR(stop.entry_fee_inr) : "Free"}
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5 text-slate-400" />
                            ~{stop.avg_visit_mins} mins
                          </span>
                          <span className="inline-flex items-center gap-1">
                            {stop.is_indoor ? (
                              <>
                                <CloudRain className="h-3.5 w-3.5 text-blue-500" />
                                Indoor / Rain-safe
                              </>
                            ) : (
                              <>
                                <Sun className="h-3.5 w-3.5 text-amber-500" />
                                Outdoor
                              </>
                            )}
                          </span>
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={() =>
                          onFocusPin({
                            place_id: stop.place_id,
                            name: stop.name,
                            lat: stop.lat,
                            lon: stop.lon,
                          })
                        }
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        <MapPin className="h-3.5 w-3.5 text-blue-600" />
                        Pin
                      </button>
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </article>
        ))}
      </div>
    </div>
  );
}
