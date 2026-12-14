import React, { useEffect, useState } from "react";
import { Calendar, IndianRupee, MapPin, Sparkles, Users } from "lucide-react";
import { api, formatINR } from "../api/client";
import { useAuth } from "../context/AuthContext";

const POPULAR_DESTINATIONS = [
  { label: "Jaipur", tag: "Heritage" },
  { label: "Goa", tag: "Beaches" },
  { label: "Varanasi", tag: "Spirituality" },
  { label: "Manali", tag: "Hills & Adventure" },
  { label: "Udaipur", tag: "Lakes & Palaces" },
  { label: "Rishikesh", tag: "Yoga & Rafting" },
  { label: "Kochi", tag: "Backwaters" },
  { label: "Leh", tag: "Himalayas" },
];

const TRAVEL_STYLES = ["Solo", "Couple", "Family", "Friends"];
const DIETARY_OPTIONS = ["Veg", "Non-Veg", "Jain"];
const INTEREST_OPTIONS = [
  "Heritage",
  "Nature",
  "Spirituality",
  "Adventure",
  "Beaches",
  "Food",
  "Shopping",
];

export default function TripPlannerForm({ onPlanCreated }) {
  const { user } = useAuth();
  const [cities, setCities] = useState([]);

  const [originCity, setOriginCity] = useState("New Delhi");
  const [destination, setDestination] = useState("Jaipur");
  const [startDate, setStartDate] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() + 14);
    return d.toISOString().split("T")[0];
  });
  const [durationDays, setDurationDays] = useState(3);
  const [budgetInr, setBudgetInr] = useState(18000);
  const [travellers, setTravellers] = useState(2);
  const [travelStyle, setTravelStyle] = useState(user?.default_travel_style || "Couple");
  const [dietaryPreference, setDietaryPreference] = useState(user?.default_dietary || "Veg");
  const [interests, setInterests] = useState(["Heritage", "Food", "Shopping"]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .listCities()
      .then((res) => setCities(res.cities || []))
      .catch(() => {});
  }, []);

  const toggleInterest = (tag) => {
    setInterests((prev) =>
      prev.includes(tag)
        ? prev.length > 1
          ? prev.filter((item) => item !== tag)
          : prev
        : [...prev, tag]
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const trip = await api.planTrip({
        origin_city: originCity.trim(),
        destination: destination.trim(),
        start_date: startDate || null,
        duration_days: Number(durationDays),
        budget_inr: Number(budgetInr),
        travellers: Number(travellers),
        travel_style: travelStyle,
        interests,
        dietary_preference: dietaryPreference,
      });
      onPlanCreated(trip);
    } catch (err) {
      setError(err.message || "Could not generate trip itinerary. Please verify city names.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:py-12">
      {/* Hero Banner */}
      <div className="mb-8 rounded-3xl bg-gradient-to-br from-slate-900 via-blue-950 to-teal-900 p-6 text-white shadow-xl sm:p-10">
        <div className="max-w-3xl">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-teal-400/20 px-3 py-1 text-xs font-semibold tracking-wide text-teal-200">
            <Sparkles className="h-3.5 w-3.5" />
            ML-Ranked Recommendations • OSRM Road Routing • Grounded AI Assistant
          </span>
          <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-4xl lg:text-5xl">
            Plan your entire India trip in seconds — routed, budgeted &amp; grounded.
          </h1>
          <p className="mt-3 text-base text-slate-200 sm:text-lg">
            Discover attractions across every Indian state, hill station, beach, and heritage town.
            Get optimized day-wise routes on OpenStreetMap, INR ₹ cost breakdowns, and an AI assistant
            grounded strictly in real place data.
          </p>
        </div>

        <div className="mt-6 flex flex-wrap gap-2">
          <span className="self-center text-xs font-medium uppercase tracking-wider text-slate-300">
            Popular India Picks:
          </span>
          {POPULAR_DESTINATIONS.map((dest) => (
            <button
              key={dest.label}
              type="button"
              onClick={() => setDestination(dest.label)}
              className={`rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                destination.toLowerCase() === dest.label.toLowerCase()
                  ? "bg-amber-400 text-slate-950"
                  : "bg-white/10 text-white hover:bg-white/20"
              }`}
            >
              {dest.label} · {dest.tag}
            </button>
          ))}
        </div>
      </div>

      {/* Main Semantic Trip Form */}
      <form
        onSubmit={handleSubmit}
        aria-labelledby="planner-form-heading"
        className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8"
      >
        <div className="mb-6 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div>
            <h2 id="planner-form-heading" className="text-xl font-bold text-slate-900">
              Trip Details &amp; Preferences
            </h2>
            <p className="text-sm text-slate-500">
              Enter any Indian city, district, hill station, or pilgrimage destination.
            </p>
          </div>
          <div className="rounded-xl bg-blue-50 px-3.5 py-2 text-sm font-semibold text-blue-800">
            Budget Target: {formatINR(budgetInr)} ({formatINR(Math.round(budgetInr / Math.max(1, travellers)))}/person)
          </div>
        </div>

        <datalist id="india-cities-list">
          {cities.map((c) => (
            <option key={`${c.name}-${c.state}`} value={c.name}>
              {c.name}, {c.state}
            </option>
          ))}
        </datalist>

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="origin-city" className="block text-sm font-semibold text-slate-700">
              Starting City (India) <span aria-hidden="true" className="text-red-600">*</span>
            </label>
            <div className="relative mt-1.5">
              <MapPin className="pointer-events-none absolute left-3 top-3.5 h-4 w-4 text-slate-400" />
              <input
                id="origin-city"
                name="origin_city"
                type="text"
                list="india-cities-list"
                required
                value={originCity}
                onChange={(e) => setOriginCity(e.target.value)}
                placeholder="e.g. Hyderabad, Mumbai, Delhi"
                className="w-full rounded-xl border border-slate-300 py-2.5 pl-9 pr-3 text-slate-900"
              />
            </div>
          </div>

          <div>
            <label htmlFor="destination-city" className="block text-sm font-semibold text-slate-700">
              Destination (India) <span aria-hidden="true" className="text-red-600">*</span>
            </label>
            <div className="relative mt-1.5">
              <MapPin className="pointer-events-none absolute left-3 top-3.5 h-4 w-4 text-teal-600" />
              <input
                id="destination-city"
                name="destination"
                type="text"
                list="india-cities-list"
                required
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                placeholder="e.g. Jaipur, Goa, Munnar, Varanasi"
                className="w-full rounded-xl border border-slate-300 py-2.5 pl-9 pr-3 text-slate-900"
              />
            </div>
          </div>

          <div>
            <label htmlFor="start-date" className="block text-sm font-semibold text-slate-700">
              Start Date
            </label>
            <div className="relative mt-1.5">
              <Calendar className="pointer-events-none absolute left-3 top-3.5 h-4 w-4 text-slate-400" />
              <input
                id="start-date"
                name="start_date"
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="w-full rounded-xl border border-slate-300 py-2.5 pl-9 pr-3 text-slate-900"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="duration-days" className="block text-sm font-semibold text-slate-700">
                Days <span aria-hidden="true" className="text-red-600">*</span>
              </label>
              <input
                id="duration-days"
                name="duration_days"
                type="number"
                min={1}
                max={14}
                required
                value={durationDays}
                onChange={(e) => setDurationDays(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-slate-900"
              />
            </div>
            <div>
              <label htmlFor="travellers-count" className="block text-sm font-semibold text-slate-700">
                Travellers <span aria-hidden="true" className="text-red-600">*</span>
              </label>
              <div className="relative mt-1.5">
                <Users className="pointer-events-none absolute left-2.5 top-3.5 h-4 w-4 text-slate-400" />
                <input
                  id="travellers-count"
                  name="travellers"
                  type="number"
                  min={1}
                  max={20}
                  required
                  value={travellers}
                  onChange={(e) => setTravellers(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 py-2.5 pl-8 pr-2.5 text-slate-900"
                />
              </div>
            </div>
          </div>
        </div>

        {/* Budget + Travel Style + Dietary */}
        <div className="mt-6 grid gap-6 lg:grid-cols-3">
          <div>
            <label htmlFor="budget-inr" className="block text-sm font-semibold text-slate-700">
              Total Budget (₹ INR) <span aria-hidden="true" className="text-red-600">*</span>
            </label>
            <div className="relative mt-1.5">
              <IndianRupee className="pointer-events-none absolute left-3 top-3.5 h-4 w-4 text-slate-500" />
              <input
                id="budget-inr"
                name="budget_inr"
                type="number"
                inputMode="numeric"
                min={1500}
                max={5000000}
                step={500}
                required
                value={budgetInr}
                onChange={(e) => setBudgetInr(e.target.value)}
                className="w-full rounded-xl border border-slate-300 py-2.5 pl-9 pr-3 font-semibold text-slate-900"
              />
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {[8000, 15000, 25000, 50000].map((preset) => (
                <button
                  key={preset}
                  type="button"
                  onClick={() => setBudgetInr(preset)}
                  className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100"
                >
                  {formatINR(preset)}
                </button>
              ))}
            </div>
          </div>

          <fieldset>
            <legend className="text-sm font-semibold text-slate-700">Travel Style</legend>
            <div className="mt-2 grid grid-cols-2 gap-2">
              {TRAVEL_STYLES.map((style) => (
                <label
                  key={style}
                  className={`flex cursor-pointer items-center justify-center gap-2 rounded-xl border px-3 py-2.5 text-sm font-medium transition ${
                    travelStyle === style
                      ? "border-blue-600 bg-blue-50 text-blue-800"
                      : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  <input
                    type="radio"
                    name="travel_style"
                    value={style}
                    checked={travelStyle === style}
                    onChange={(e) => setTravelStyle(e.target.value)}
                    className="accent-blue-600"
                  />
                  <span>{style}</span>
                </label>
              ))}
            </div>
          </fieldset>

          <fieldset>
            <legend className="text-sm font-semibold text-slate-700">Dietary Preference</legend>
            <div className="mt-2 grid grid-cols-3 gap-2">
              {DIETARY_OPTIONS.map((diet) => (
                <label
                  key={diet}
                  className={`flex cursor-pointer items-center justify-center gap-1.5 rounded-xl border px-2.5 py-2.5 text-sm font-medium transition ${
                    dietaryPreference === diet
                      ? "border-teal-600 bg-teal-50 text-teal-800"
                      : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  <input
                    type="radio"
                    name="dietary_preference"
                    value={diet}
                    checked={dietaryPreference === diet}
                    onChange={(e) => setDietaryPreference(e.target.value)}
                    className="accent-teal-600"
                  />
                  <span>{diet}</span>
                </label>
              ))}
            </div>
          </fieldset>
        </div>

        {/* Interests multi-select */}
        <fieldset className="mt-6">
          <legend className="text-sm font-semibold text-slate-700">
            Interests (Used by Scikit-learn TF-IDF Recommender)
          </legend>
          <div className="mt-2 flex flex-wrap gap-2.5">
            {INTEREST_OPTIONS.map((tag) => {
              const checked = interests.includes(tag);
              return (
                <label
                  key={tag}
                  className={`inline-flex cursor-pointer items-center gap-2 rounded-full border px-4 py-2 text-sm font-medium transition ${
                    checked
                      ? "border-slate-900 bg-slate-900 text-white"
                      : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  <input
                    type="checkbox"
                    name="interests"
                    value={tag}
                    checked={checked}
                    onChange={() => toggleInterest(tag)}
                    className="sr-only"
                  />
                  <span>{tag}</span>
                </label>
              );
            })}
          </div>
        </fieldset>

        {error && (
          <div role="alert" className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <div className="mt-7 flex flex-wrap items-center justify-between gap-4 border-t border-slate-100 pt-5">
          <p className="text-xs text-slate-500">
            Uses OpenStreetMap Nominatim, Overpass API, OSRM road routing, and Scikit-learn ranking.
          </p>
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-teal-600 px-6 py-3.5 text-base font-semibold text-white shadow-md transition hover:from-blue-700 hover:to-teal-700 disabled:opacity-60"
          >
            <Sparkles className="h-5 w-5" />
            {loading ? "Discovering Places & Optimizing Route..." : "Generate Smart India Itinerary"}
          </button>
        </div>
      </form>
    </section>
  );
}
