const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

export function formatINR(value) {
  const num = Number(value || 0);
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(num);
}

async function apiRequest(path, options = {}) {
  const token = localStorage.getItem("tripwise_token");
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail =
      typeof data.detail === "string"
        ? data.detail
        : Array.isArray(data.detail)
          ? data.detail.map((e) => e.msg).join(", ")
          : `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return data;
}

export const api = {
  health: () => apiRequest("/health"),
  register: (payload) =>
    apiRequest("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    apiRequest("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => apiRequest("/api/auth/me"),

  listCities: (q = "") =>
    apiRequest(`/api/places/cities${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  discoverPlaces: (destination) =>
    apiRequest(`/api/places/discover?destination=${encodeURIComponent(destination)}`),

  planTrip: (payload) =>
    apiRequest("/api/trips/plan", { method: "POST", body: JSON.stringify(payload) }),
  listMyTrips: () => apiRequest("/api/trips"),
  getTrip: (tripId) => apiRequest(`/api/trips/${tripId}`),
  getPublicTrip: (slug) => apiRequest(`/api/trips/public/${encodeURIComponent(slug)}`),
  claimTrip: (tripId) =>
    apiRequest(`/api/trips/${tripId}/claim`, { method: "POST" }),
  updateTrip: (tripId, payload) =>
    apiRequest(`/api/trips/${tripId}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteTrip: (tripId) =>
    apiRequest(`/api/trips/${tripId}`, { method: "DELETE" }),

  chatAssistant: (payload) =>
    apiRequest("/api/assistant/chat", { method: "POST", body: JSON.stringify(payload) }),
};
