import React from "react";
import { Compass, FolderHeart, LogOut, PlusCircle, UserCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar({ onNewTrip, onOpenSavedTrips, onOpenAuth, hasActiveTrip }) {
  const { user, logout } = useAuth();

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <a
          href="/"
          onClick={(e) => {
            e.preventDefault();
            onNewTrip();
          }}
          className="flex items-center gap-2.5 text-slate-900 no-underline"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-teal-600 text-white shadow-sm">
            <Compass className="h-5 w-5" />
          </span>
          <div>
            <span className="text-lg font-bold tracking-tight">TripWise AI</span>
            <span className="ml-2 hidden rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800 sm:inline-block">
              All-India • ₹ INR
            </span>
          </div>
        </a>

        <nav aria-label="Primary navigation" className="flex items-center gap-2 sm:gap-3">
          {hasActiveTrip && (
            <button
              type="button"
              onClick={onNewTrip}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <PlusCircle className="h-4 w-4 text-blue-600" />
              <span className="hidden sm:inline">Plan New Trip</span>
              <span className="sm:hidden">New</span>
            </button>
          )}

          {user ? (
            <>
              <button
                type="button"
                onClick={onOpenSavedTrips}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                <FolderHeart className="h-4 w-4 text-teal-600" />
                <span>My Trips</span>
              </button>
              <div className="hidden items-center gap-2 rounded-lg bg-slate-100 px-3 py-1.5 text-sm text-slate-700 md:flex">
                <UserCheck className="h-4 w-4 text-blue-600" />
                <span className="max-w-[140px] truncate font-medium">{user.full_name}</span>
              </div>
              <button
                type="button"
                onClick={logout}
                aria-label="Log out"
                title="Log out"
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-2 text-sm text-slate-600 hover:bg-slate-100"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <button
              type="button"
              onClick={onOpenAuth}
              className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800"
            >
              Sign In / Save Trips
            </button>
          )}
        </nav>
      </div>
    </header>
  );
}
