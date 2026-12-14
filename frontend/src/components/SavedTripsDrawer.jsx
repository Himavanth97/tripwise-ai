import React, { useEffect, useRef, useState } from "react";
import { ExternalLink, Trash2, X } from "lucide-react";
import { api, formatINR } from "../api/client";

export default function SavedTripsDrawer({ open, onClose, onSelectTrip }) {
  const dialogRef = useRef(null);
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
      loadTrips();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  const loadTrips = async () => {
    setLoading(true);
    setError("");
    try {
      const list = await api.listMyTrips();
      setTrips(list || []);
    } catch (err) {
      setError(err.message || "Could not load saved trips.");
    } finally {
      setLoading(false);
    }
  };

  const handleOpenTrip = async (tripId) => {
    try {
      const fullTrip = await api.getTrip(tripId);
      onSelectTrip(fullTrip);
      onClose();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (tripId) => {
    try {
      await api.deleteTrip(tripId);
      setTrips((prev) => prev.filter((t) => t.id !== tripId));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <dialog
      ref={dialogRef}
      onCancel={onClose}
      aria-labelledby="saved-trips-title"
      className="m-auto w-full max-w-2xl rounded-2xl border border-slate-200 bg-white p-0 shadow-2xl"
    >
      <div className="p-6">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div>
            <h1 id="saved-trips-title" className="text-xl font-bold text-slate-900">
              My Saved India Trips
            </h1>
            <p className="text-sm text-slate-500">Open, share, or manage your saved itineraries.</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close saved trips"
            className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="scrollable-panel mt-4 max-h-[60dvh] space-y-3 overflow-y-auto">
          {loading && <p className="text-sm text-slate-500">Loading your saved trips...</p>}
          {error && (
            <div role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}
          {!loading && trips.length === 0 && (
            <p className="rounded-xl border border-dashed border-slate-300 p-6 text-center text-sm text-slate-500">
              No saved trips yet. Generate any India trip while signed in (or click Save Trip) to store it here!
            </p>
          )}

          {trips.map((t) => (
            <div
              key={t.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-slate-50/70 p-4"
            >
              <div>
                <h2 className="text-base font-bold text-slate-900">{t.title}</h2>
                <p className="text-xs text-slate-600">
                  {t.origin_city} → {t.destination} ({t.destination_state}) • {t.duration_days} Days • {t.travellers} Travellers
                </p>
                <p className="mt-1 text-xs font-semibold text-slate-700">
                  Est. {formatINR(t.estimated_total_inr)} / Budget {formatINR(t.budget_inr)}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => handleOpenTrip(t.id)}
                  className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-2 text-xs font-semibold text-white hover:bg-blue-700"
                >
                  <ExternalLink className="h-3.5 w-3.5" /> Open
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(t.id)}
                  aria-label={`Delete ${t.title}`}
                  className="rounded-lg border border-red-200 bg-white p-2 text-red-600 hover:bg-red-50"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </dialog>
  );
}
