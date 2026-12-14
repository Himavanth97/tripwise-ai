import React, { useState } from "react";
import {
  BedDouble,
  BookmarkCheck,
  Bot,
  CalendarDays,
  Check,
  Compass,
  Copy,
  IndianRupee,
  Map as MapIcon,
  MapPin,
  Share2,
  Sparkles,
  Users,
} from "lucide-react";
import { api, formatINR } from "../api/client";
import { useAuth } from "../context/AuthContext";
import AssistantChat from "./AssistantChat";
import BudgetPanel from "./BudgetPanel";
import HotelsFoodPanel from "./HotelsFoodPanel";
import InteractiveMap from "./InteractiveMap";
import ItineraryTimeline from "./ItineraryTimeline";

const TABS = [
  { id: "itinerary", label: "Day-Wise Itinerary", icon: CalendarDays },
  { id: "places", label: "Places Discovery", icon: Compass },
  { id: "stays", label: "Hotels & Food", icon: BedDouble },
  { id: "budget", label: "Budget (₹ INR)", icon: IndianRupee },
  { id: "assistant", label: "AI Assistant", icon: Bot, mobileOnly: true },
];

export default function TripDashboard({
  trip,
  onTripUpdated,
  onRequireAuth,
  readOnly = false,
}) {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState("itinerary");
  const [activeDay, setActiveDay] = useState("all");
  const [focusedPin, setFocusedPin] = useState(null);
  const [showHotels, setShowHotels] = useState(true);
  const [showRestaurants, setShowRestaurants] = useState(true);
  const [placeFilter, setPlaceFilter] = useState("All");
  const [copiedShare, setCopiedShare] = useState(false);
  const [savingClaim, setSavingClaim] = useState(false);

  const shareUrl = `${window.location.origin}/share/${trip.share_slug}`;

  const handleCopyShareLink = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl);
      setCopiedShare(true);
      setTimeout(() => setCopiedShare(false), 2500);
    } catch {
      window.prompt("Copy your public share link:", shareUrl);
    }
  };

  const handleClaimTrip = async () => {
    if (!user) {
      onRequireAuth?.();
      return;
    }
    setSavingClaim(true);
    try {
      const updated = await api.claimTrip(trip.id);
      onTripUpdated?.(updated);
    } finally {
      setSavingClaim(false);
    }
  };

  const handleFocusPin = (pin) => {
    setFocusedPin({ ...pin, _ts: Date.now() });
    if (pin.day_number) {
      setActiveDay(pin.day_number);
    }
  };

  const filteredPlaces = (trip.places_data || []).filter((p) => {
    if (placeFilter === "Indoor") return p.is_indoor;
    if (placeFilter === "Free") return p.entry_fee_inr === 0;
    return true;
  });

  const isOwnedByCurrentUser = user && trip.user_id === user.id;

  return (
    <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
      {/* Top Trip Summary Banner */}
      <section className="mb-6 rounded-3xl border border-slate-200 bg-white p-5 shadow-xs sm:p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold text-teal-700">
              <span className="rounded-full bg-teal-50 px-2.5 py-1 ring-1 ring-teal-200">
                {trip.origin_city} → {trip.destination}, {trip.destination_state || "India"}
              </span>
              {readOnly && (
                <span className="rounded-full bg-amber-100 px-2.5 py-1 text-amber-800">
                  Public Read-Only View
                </span>
              )}
            </div>
            <h1 className="mt-2 text-2xl font-extrabold tracking-tight text-slate-900 sm:text-3xl">
              {trip.title}
            </h1>
            <div className="mt-2 flex flex-wrap items-center gap-4 text-sm text-slate-600">
              <span className="inline-flex items-center gap-1">
                <CalendarDays className="h-4 w-4 text-slate-400" />
                {trip.duration_days} Days {trip.start_date ? `• From ${trip.start_date}` : ""}
              </span>
              <span className="inline-flex items-center gap-1">
                <Users className="h-4 w-4 text-slate-400" />
                {trip.travellers} Travellers ({trip.travel_style})
              </span>
              <span className="inline-flex items-center gap-1 font-semibold text-slate-800">
                <IndianRupee className="h-4 w-4 text-slate-400" />
                Est. {formatINR(trip.budget_breakdown?.estimated_total_inr)} / Budget {formatINR(trip.budget_inr)}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {!readOnly && !isOwnedByCurrentUser && (
              <button
                type="button"
                disabled={savingClaim}
                onClick={handleClaimTrip}
                className="inline-flex items-center gap-1.5 rounded-xl border border-blue-200 bg-blue-50 px-3.5 py-2 text-sm font-semibold text-blue-800 hover:bg-blue-100"
              >
                <BookmarkCheck className="h-4 w-4" />
                {savingClaim ? "Saving..." : user ? "Save to My Trips" : "Sign In to Save"}
              </button>
            )}
            {isOwnedByCurrentUser && (
              <span className="inline-flex items-center gap-1 rounded-xl bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700 ring-1 ring-emerald-200">
                <Check className="h-3.5 w-3.5" /> Saved to Account
              </span>
            )}
            <button
              type="button"
              onClick={handleCopyShareLink}
              className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800"
            >
              {copiedShare ? <Copy className="h-4 w-4 text-teal-400" /> : <Share2 className="h-4 w-4" />}
              {copiedShare ? "Public Link Copied!" : "Share Public Trip Link"}
            </button>
          </div>
        </div>
      </section>

      {/* Main Split-Screen Dashboard */}
      <div className="grid gap-6 lg:grid-cols-[1.25fr_0.95fr]">
        {/* Left Column: Tabs + Content */}
        <div className="min-w-0 space-y-4">
          <div
            role="tablist"
            aria-label="Trip sections"
            className="flex flex-wrap gap-1.5 rounded-2xl border border-slate-200 bg-white p-1.5 shadow-xs"
          >
            {TABS.map((tab) => {
              const Icon = tab.icon;
              const selected = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition sm:text-sm ${
                    tab.mobileOnly ? "lg:hidden" : ""
                  } ${
                    selected
                      ? "bg-slate-900 text-white shadow-xs"
                      : "text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          <div role="tabpanel">
            {activeTab === "itinerary" && (
              <ItineraryTimeline
                itinerary={trip.itinerary_data || []}
                activeDay={activeDay}
                onSelectDay={setActiveDay}
                onFocusPin={handleFocusPin}
              />
            )}

            {activeTab === "places" && (
              <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs sm:p-5">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                  <div>
                    <h2 className="text-base font-bold text-slate-900">
                      Discovered Attractions in {trip.destination}
                    </h2>
                    <p className="text-xs text-slate-500">
                      Ranked with Scikit-learn TF-IDF &amp; Cosine Similarity for {trip.interests.join(", ")}
                    </p>
                  </div>
                  <div className="flex gap-1.5">
                    {["All", "Indoor", "Free"].map((f) => (
                      <button
                        key={f}
                        type="button"
                        onClick={() => setPlaceFilter(f)}
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          placeFilter === f
                            ? "bg-blue-600 text-white"
                            : "border border-slate-200 bg-slate-50 text-slate-700"
                        }`}
                      >
                        {f === "Indoor" ? "Indoor (Rain-Safe)" : f}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  {filteredPlaces.map((p) => (
                    <article
                      key={p.id}
                      className="flex flex-col justify-between rounded-xl border border-slate-200 bg-slate-50/70 p-3.5"
                    >
                      <div>
                        <div className="flex items-center justify-between gap-2">
                          <span className="rounded bg-blue-100 px-2 py-0.5 text-[11px] font-semibold text-blue-800">
                            {p.category}
                          </span>
                          <span className="inline-flex items-center gap-1 rounded bg-emerald-100 px-2 py-0.5 text-[11px] font-bold text-emerald-800">
                            <Sparkles className="h-3 w-3" /> {Math.round(p.match_score)}%
                          </span>
                        </div>
                        <h3 className="mt-2 text-sm font-bold text-slate-900">{p.name}</h3>
                        <p className="mt-1 text-xs text-slate-600">{p.description}</p>
                        <div className="mt-2 flex flex-wrap gap-1">
                          {(p.match_reasons || []).map((reason) => (
                            <span
                              key={reason}
                              className="rounded bg-white px-2 py-0.5 text-[11px] text-slate-600 ring-1 ring-slate-200"
                            >
                              {reason}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div className="mt-3 flex items-center justify-between border-t border-slate-200/80 pt-2 text-xs">
                        <span className="font-semibold text-slate-700">
                          {p.entry_fee_inr > 0 ? formatINR(p.entry_fee_inr) : "Free entry"}
                        </span>
                        <button
                          type="button"
                          onClick={() =>
                            handleFocusPin({ place_id: p.id, name: p.name, lat: p.lat, lon: p.lon })
                          }
                          className="inline-flex items-center gap-1 font-semibold text-blue-700 hover:underline"
                        >
                          <MapPin className="h-3.5 w-3.5" /> Show on Map
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              </div>
            )}

            {activeTab === "stays" && (
              <HotelsFoodPanel trip={trip} onFocusPin={handleFocusPin} />
            )}

            {activeTab === "budget" && <BudgetPanel budget={trip.budget_breakdown} />}

            {activeTab === "assistant" && (
              <div className="lg:hidden">
                <AssistantChat trip={trip} onFocusPin={handleFocusPin} />
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Sticky Interactive OpenStreetMap + Grounded AI Travel Assistant */}
        <div className="space-y-5 lg:sticky lg:top-20 lg:self-start">
          <section className="rounded-2xl border border-slate-200 bg-white p-3 shadow-xs">
            <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2 px-1">
              <div className="flex items-center gap-1.5 text-sm font-bold text-slate-900">
                <MapIcon className="h-4 w-4 text-blue-600" />
                <span>Interactive Route Map</span>
              </div>
              <div className="flex items-center gap-3 text-xs font-medium text-slate-700">
                <label className="inline-flex cursor-pointer items-center gap-1">
                  <input
                    type="checkbox"
                    checked={showHotels}
                    onChange={(e) => setShowHotels(e.target.checked)}
                    className="accent-purple-600"
                  />
                  Hotels
                </label>
                <label className="inline-flex cursor-pointer items-center gap-1">
                  <input
                    type="checkbox"
                    checked={showRestaurants}
                    onChange={(e) => setShowRestaurants(e.target.checked)}
                    className="accent-orange-600"
                  />
                  Food
                </label>
              </div>
            </div>

            <div className="h-[360px]">
              <InteractiveMap
                trip={trip}
                activeDay={activeDay}
                focusedPin={focusedPin}
                showHotels={showHotels}
                showRestaurants={showRestaurants}
              />
            </div>
          </section>

          <div className="hidden lg:block">
            <AssistantChat trip={trip} onFocusPin={handleFocusPin} />
          </div>
        </div>
      </div>
    </main>
  );
}
