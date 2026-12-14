import React, { useEffect, useState } from "react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { api } from "./api/client";
import AuthDialog from "./components/AuthDialog";
import Navbar from "./components/Navbar";
import SavedTripsDrawer from "./components/SavedTripsDrawer";
import TripDashboard from "./components/TripDashboard";
import TripPlannerForm from "./components/TripPlannerForm";

function TripWiseShell() {
  const { user } = useAuth();
  const [activeTrip, setActiveTrip] = useState(null);
  const [isPublicView, setIsPublicView] = useState(false);
  const [publicError, setPublicError] = useState("");
  const [authOpen, setAuthOpen] = useState(false);
  const [savedOpen, setSavedOpen] = useState(false);

  // Support direct public share links: /share/<slug>
  useEffect(() => {
    const match = window.location.pathname.match(/^\/share\/([a-zA-Z0-9_-]+)$/);
    if (match) {
      const slug = match[1];
      setIsPublicView(true);
      api
        .getPublicTrip(slug)
        .then((trip) => setActiveTrip(trip))
        .catch((err) => setPublicError(err.message || "Shared itinerary not found."));
    }
  }, []);

  const handlePlanCreated = (trip) => {
    setIsPublicView(false);
    setPublicError("");
    setActiveTrip(trip);
    window.history.replaceState({}, "", "/");
  };

  const handleResetToPlanner = () => {
    setActiveTrip(null);
    setIsPublicView(false);
    setPublicError("");
    window.history.pushState({}, "", "/");
  };

  const handleAuthenticated = async () => {
    // Automatically attach anonymous active trip to newly signed-in user
    if (activeTrip && !activeTrip.user_id && !isPublicView) {
      try {
        const claimed = await api.claimTrip(activeTrip.id);
        setActiveTrip(claimed);
      } catch {
        // Ignore if already claimed
      }
    }
  };

  return (
    <div className="min-h-dvh bg-slate-50">
      <Navbar
        hasActiveTrip={Boolean(activeTrip)}
        onNewTrip={handleResetToPlanner}
        onOpenSavedTrips={() => setSavedOpen(true)}
        onOpenAuth={() => setAuthOpen(true)}
      />

      {publicError ? (
        <div className="mx-auto max-w-xl px-4 py-16 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Shared Trip Unavailable</h1>
          <p className="mt-2 text-sm text-slate-600">{publicError}</p>
          <button
            type="button"
            onClick={handleResetToPlanner}
            className="mt-5 rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white"
          >
            Plan a New India Trip
          </button>
        </div>
      ) : activeTrip ? (
        <TripDashboard
          trip={activeTrip}
          readOnly={isPublicView}
          onTripUpdated={setActiveTrip}
          onRequireAuth={() => setAuthOpen(true)}
        />
      ) : (
        <TripPlannerForm onPlanCreated={handlePlanCreated} />
      )}

      <AuthDialog
        open={authOpen}
        onClose={() => setAuthOpen(false)}
        onAuthenticated={handleAuthenticated}
      />

      {user && (
        <SavedTripsDrawer
          open={savedOpen}
          onClose={() => setSavedOpen(false)}
          onSelectTrip={(trip) => {
            setIsPublicView(false);
            setActiveTrip(trip);
            window.history.replaceState({}, "", "/");
          }}
        />
      )}
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <TripWiseShell />
    </AuthProvider>
  );
}
