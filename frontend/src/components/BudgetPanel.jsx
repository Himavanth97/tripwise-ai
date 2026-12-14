import React from "react";
import { AlertTriangle, CheckCircle2, IndianRupee, Lightbulb } from "lucide-react";
import { formatINR } from "../api/client";

const SEGMENTS = [
  { key: "intercity_transport_inr", label: "Intercity Transport", color: "#2563eb" },
  { key: "stay_inr", label: "Stay & Accommodation", color: "#7c3aed" },
  { key: "food_inr", label: "Food & Dining", color: "#ea580c" },
  { key: "local_transport_inr", label: "Local Transport", color: "#0d9488" },
  { key: "activities_inr", label: "Entry Tickets & Activities", color: "#eab308" },
];

export default function BudgetPanel({ budget }) {
  if (!budget) return null;

  const total = Math.max(1, budget.estimated_total_inr || 1);
  let cumulative = 0;
  const radius = 54;
  const circumference = 2 * Math.PI * radius;

  const arcs = SEGMENTS.map((seg) => {
    const val = Number(budget[seg.key] || 0);
    const pct = val / total;
    const dash = pct * circumference;
    const offset = -cumulative * circumference;
    cumulative += pct;
    return { ...seg, val, pct, dash, offset };
  });

  return (
    <div className="space-y-5">
      {/* Status Banner */}
      <div
        className={`rounded-2xl border p-4 sm:p-5 ${
          budget.is_over_budget
            ? "border-rose-200 bg-rose-50 text-rose-950"
            : "border-emerald-200 bg-emerald-50 text-emerald-950"
        }`}
      >
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            {budget.is_over_budget ? (
              <AlertTriangle className="mt-0.5 h-6 w-6 shrink-0 text-rose-600" />
            ) : (
              <CheckCircle2 className="mt-0.5 h-6 w-6 shrink-0 text-emerald-600" />
            )}
            <div>
              <h3 className="text-base font-bold">
                {budget.is_over_budget
                  ? `Estimated Cost Exceeds Budget by ${formatINR(Math.abs(budget.difference_inr))}`
                  : `Fits Within Budget (${formatINR(budget.difference_inr)} buffer remaining)`}
              </h3>
              <p className="mt-0.5 text-sm opacity-90">
                Estimated Total: <strong>{formatINR(budget.estimated_total_inr)}</strong> vs. Your Target:{" "}
                <strong>{formatINR(budget.user_budget_inr)}</strong> ({formatINR(budget.per_person_inr)}/person)
              </p>
            </div>
          </div>
          <span className="inline-flex items-center gap-1 rounded-xl bg-white/80 px-3 py-1.5 text-xs font-bold shadow-xs">
            <IndianRupee className="h-3.5 w-3.5" /> {budget.recommended_hotel_tier} Tier
          </span>
        </div>
      </div>

      {/* Donut Chart + Category Bars */}
      <div className="grid gap-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-xs md:grid-cols-[200px_1fr] md:items-center">
        <div className="relative mx-auto flex h-40 w-40 items-center justify-center">
          <svg viewBox="0 0 140 140" className="h-40 w-40 -rotate-90" aria-label="INR Budget Breakdown Chart">
            <circle cx="70" cy="70" r={radius} fill="none" stroke="#f1f5f9" strokeWidth="18" />
            {arcs.map((arc) => (
              <circle
                key={arc.key}
                cx="70"
                cy="70"
                r={radius}
                fill="none"
                stroke={arc.color}
                strokeWidth="18"
                strokeDasharray={`${arc.dash} ${circumference}`}
                strokeDashoffset={arc.offset}
              />
            ))}
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
            <span className="text-[11px] font-semibold uppercase text-slate-500">Total Est.</span>
            <span className="text-base font-extrabold text-slate-900">
              {formatINR(budget.estimated_total_inr)}
            </span>
          </div>
        </div>

        <div className="space-y-3">
          {arcs.map((arc) => (
            <div key={arc.key}>
              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-2 font-medium text-slate-700">
                  <span className="h-3 w-3 rounded-full" style={{ backgroundColor: arc.color }} />
                  {arc.label}
                </span>
                <span className="font-bold text-slate-900">
                  {formatINR(arc.val)}{" "}
                  <span className="text-xs font-normal text-slate-500">
                    ({Math.round(arc.pct * 100)}%)
                  </span>
                </span>
              </div>
              <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${Math.round(arc.pct * 100)}%`, backgroundColor: arc.color }}
                />
              </div>
              {arc.key === "intercity_transport_inr" && budget.intercity_mode_note && (
                <p className="mt-0.5 text-xs text-slate-500">{budget.intercity_mode_note}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Cheaper Alternatives if Over Budget */}
      {budget.cheaper_alternatives && budget.cheaper_alternatives.length > 0 && (
        <section className="rounded-2xl border border-amber-200 bg-amber-50/70 p-4 sm:p-5">
          <div className="flex items-center gap-2 text-amber-900">
            <Lightbulb className="h-5 w-5 text-amber-600" />
            <h3 className="text-base font-bold">Smart Cost-Saving Alternatives (INR ₹)</h3>
          </div>
          <ul className="mt-3 space-y-2.5">
            {budget.cheaper_alternatives.map((alt, idx) => (
              <li
                key={idx}
                className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-200/80 bg-white px-3.5 py-2.5 text-sm"
              >
                <div>
                  <span className="mr-2 rounded bg-amber-100 px-2 py-0.5 text-xs font-bold text-amber-800">
                    {alt.category}
                  </span>
                  <span className="text-slate-800">{alt.suggestion}</span>
                </div>
                <span className="font-bold text-emerald-700">
                  Save ~{formatINR(alt.potential_savings_inr)}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
